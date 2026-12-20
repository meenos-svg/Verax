"""
The leech: pulls facts out of a big borrowed model (Gemma 4 12B by default, Apache 2.0) into cards for tiny's bank.

A model's knowledge isn't stored as neat facts that can be copied out. The only way to get it is to ask. So, topic by
topic (see topics.py):

1. Gemma lists the things (two different prompts; only things on both lists are kept).
2. Each thing is asked three ways. If the answers don't agree, Gemma was guessing: the fact is dropped and goes on
   the debunked shelf as a caught bluff. "UNKNOWN" on any wording drops the fact quietly (an honest "don't know").
3. Answers that agree are cross-checked with Wikidata or PubChem where they can be. A match is "cross-checked". A
   clash goes on the debunked shelf with the source's value and isn't offered as a card. With no source, the card
   still comes, but the app gives it a red note so it's checked one by one.
4. Facts on the phone's debunked shelf (exported from the app) are never learned again.
5. For each kind, Gemma writes practice wordings ("how dense is {t}") that tiny can drill when the kind is new.

Nothing here files a card. The output is one JSON file the phone app imports into the unchecked pile, where every
card waits for Phillip's OK.

    python leech.py OUT.json [--model google/gemma-4-12B-it] [--topics all] [--things 60] [--debunked shelf.json]
"""
import argparse
import json
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone

import sources
from topics import pick
import fill
from units import read, convert, fmt, close, DIMS, TEMPS

FORMAT = "verax-leech/1"
RULE = ("Reply with only the answer: {hint}. No sentence, no explanation. "
        "If you don't know, or it doesn't apply, reply UNKNOWN.")
MAX_ASK = 10     # tiny's longest question, in words


# ------------------------------------------------------------------------------------------------ prompts ---
def list_prompts(topic, n, avoid=(), letters=""):
    """
    The two list prompts. With [avoid] (things already asked) Gemma is told to leave those out, and with [letters]
    the second list only takes names starting with those letters, so each run reaches a different slice of what
    Gemma knows instead of the same first 60.
    """
    skip = ""
    if avoid:
        skip = " Leave out these, they're done: " + ", ".join(list(avoid)[:80]) + "."
    second = f"Name {n} {topic.things} that most people have heard of."
    if letters:
        second = f"Name up to {n} {topic.things} whose names start with one of these letters: {', '.join(letters)}."
    return [
        f"List {n} well-known {topic.things}. One per line, each a single common English word in lowercase "
        f"(like: {topic.example}). No numbers, no notes.{skip}",
        f"{second} Write each as one lowercase word on its own line, nothing else.{skip}",
    ]


def fact_prompts(topic, thing):
    rule = RULE.format(hint=topic.hint or "as short as possible")
    return [q.replace("{t}", thing).replace("{T}", thing.capitalize()) + "\n" + rule for q in topic.ask]


def wording_prompt(topic, n=12):
    return (f"Write {n} different short questions a person might ask to get the {topic.what} of one of these: {topic.things}. "
            f"Each question asks for that value itself, not a yes/no question. "
            f"Write the word THING where the name goes. Plain everyday words, lowercase, no numbers, "
            f"at most {MAX_ASK} words each, one per line, nothing else.")


# ------------------------------------------------------------------------------------------------ parsing ---
WORD = re.compile(r"^[a-z]{3,20}$")


def parse_list(reply):
    """A list reply -> one-word lowercase names, in order, no repeats."""
    out = []
    for line in reply.splitlines():
        w = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", line).strip().strip(".,*").lower()
        w = re.sub(r"\s*\(.*\)$", "", w)
        if WORD.match(w) and w not in out:
            out.append(w)
    return out


def things_from(replies):
    """
    Things on both lists first, then the rest of either list. (The first run kept only things on both lists, and
    topics like compounds and minerals came back with 2 to 5 things. A made-up thing still has to survive 3 wordings.)
    """
    a, b = parse_list(replies[0]), parse_list(replies[1])
    both = [t for t in a if t in b]
    return list(dict.fromkeys(both + a + b))


def tidy(raw, topic=None):
    """
    A reply without Gemma's leftovers: thinking that leaked ("1766.3\nthought\n1766.3" -> the part after the last
    "thought"), the hint said back ("a number in degrees Celsius: 1473" -> "1473"), and "1 inch = 2.54 cm" -> "2.54 cm".
    """
    r = raw.replace("<|channel>", "").replace("<channel|>", "")
    parts = re.split(r"(?im)^\s*thought\s*$", r)
    r = parts[-1].strip() if len(parts) > 1 else r.strip()
    lines = [l for l in r.splitlines() if l.strip() and l.strip() not in (".", "…")]
    r = lines[0].strip() if lines else ""
    if topic is not None and topic.hint and r.lower().startswith(topic.hint.lower()):
        r = r[len(topic.hint):].lstrip(" :.-")
    r = re.sub(r"(?i)^(a|one) (number|whole number|year)[^:]*:\s*", "", r)
    if "=" in r:
        r = r.rsplit("=", 1)[1].strip()
    return r


SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")


def clean_text(s, cased=False):
    """'The **Euro** (EUR).' -> 'euro'."""
    s = s.strip().splitlines()[0] if s.strip() else ""
    s = s.translate(SUB).replace("*", "").replace("`", "").strip()
    s = re.sub(r"\s*\(.*?\)", "", s)
    s = re.sub(r"^(answer|reply)\s*:\s*", "", s, flags=re.I)
    s = s.strip(" .,:;\"'")
    if not cased:
        s = s.lower()
        s = re.sub(r"^(the|a|an)\s+", "", s)
    return s


def unknown(s):
    return not s.strip() or "unknown" in s.lower() or "i don't know" in s.lower() or "not sure" in s.lower()


def answer(topic, raw):
    """One reply -> a comparable answer: (number, unit) for numbers, a cleaned string for text, None if unusable."""
    raw = tidy(raw, topic)
    if unknown(raw):
        return None
    if topic.type == "text":
        t = clean_text(raw, topic.cased)
        t = topic.aliases.get(t, t)
        return t if t and len(t) <= 40 else None
    r = read(raw)
    if r is None:
        return None
    if topic.kind == "metric":
        c = convert("metric", *r)
        return (c[0], c[1], r) if c else None
    unit = r[1]
    if not unit:   # a bare number is taken to be in the unit the question asked for
        unit = "c" if topic.kind in TEMPS else DIMS.get(topic.kind, ("",))[0]
    return convert(topic.kind, r[0], unit)


def words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def same_text(a, b, cased=False):
    """Two answers name the same thing: equal, or every word of one is in the other ('yen' / 'japanese yen')."""
    if cased:
        return a == b
    a, b = a.lower(), b.lower()
    if a == b:
        return True
    wa, wb = words(a), words(b)
    return bool(wa) and bool(wb) and (wa <= wb or wb <= wa)


def same(topic, a, b):
    if topic.type == "text":
        return same_text(a, b, topic.cased)
    if a[1] != b[1]:
        return False
    return close(a[0], b[0], topic.tol)


def agree(topic, answers):
    """
    The three answers -> ("agree", the answer) when all three are the same, ("unknown", None) when any wording got no
    usable answer, or ("disagree", distinct answers).
    """
    if any(a is None for a in answers):
        return "unknown", None
    if all(same(topic, answers[0], a) for a in answers[1:]):
        if topic.type == "text":
            # the shortest spelling ("yen" over "japanese yen")
            return "agree", min(answers, key=len)
        nums = sorted(a[0] for a in answers)
        mid = nums[1]
        best = min(answers, key=lambda a: abs(a[0] - mid))
        return "agree", best
    distinct = []
    for a in answers:
        if not any(same(topic, a, d) for d in distinct):
            distinct.append(a)
    return "disagree", distinct


def show(topic, a):
    """An answer as a card value: '7.874 g/cm3', '2.54 cm', 'paris'."""
    if topic.type == "text":
        return a
    if topic.kind == "metric":
        raw = a[2]
        return fmt(raw[0], raw[1])
    if topic.kind in ("year", "invented"):
        return str(int(round(a[0])))
    return fmt(a[0], a[1])


def matches_source(topic, a, src):
    """Gemma's answer fits any of the source's values (a source may hold several: France has the euro and the CFP franc)."""
    for v in src["values"]:
        if topic.type == "text":
            label, alts = v
            if any(same_text(a, x, topic.cased) for x in [label] + alts):
                return True
        else:
            if (topic.kind == "metric" and a[1] == v[1] and close(a[0], v[0], topic.tol)) or \
               (topic.kind != "metric" and a[1] == v[1] and close(a[0], v[0], topic.tol)):
                return True
    return False


def source_value(topic, src):
    v = src["best"]
    if topic.type == "text":
        return v[0] if topic.cased else v[0].lower()
    if topic.kind in ("year", "invented"):
        return str(int(round(v[0])))
    return fmt(v[0], v[1])


YES_NO = {"is", "are", "does", "do", "did", "can", "could", "will", "would", "has", "have", "was", "were", "should"}


def parse_wordings(reply, keep=6, topic=None):
    """
    Gemma's practice questions -> tiny shapes with {t}: letters only, 2 to MAX_ASK words, one THING, asking for the
    value (no yes/no questions: "does the THING have fur" taught nothing about its class), and, given a topic, using
    a word of the kind ("how hard", "janka") so it asks for this kind and not another.
    """
    out = []
    stems = {w[:4] for w in re.findall(r"[a-z]+", ((topic.kind + " " + topic.what + " " + " ".join(topic.cue)) if topic else "").lower()) if len(w) > 3}
    for line in reply.splitlines():
        line = re.sub(r"[\[\]{}<>()*]", "", line)
        q = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", line).strip().strip("\"'“”").lower()
        q = re.sub(r"[?.!,]", "", q)
        q = re.sub(r"\bthings\b", "{t}s", q)
        q = re.sub(r"\bthing\b", "{t}", q)
        ws = q.split()
        if not (2 <= len(ws) <= MAX_ASK) or q.count("{t}") != 1:
            continue
        if not all(re.fullmatch(r"[a-z']+", w) or w in ("{t}", "{t}s") for w in ws):
            continue
        if ws[0] in YES_NO and not (len(ws) > 2 and ws[1] == "you" and ws[2] in ("tell", "find", "name", "give", "say")):
            continue
        if stems and not any(w[:4] in stems for w in ws if len(w) > 3):
            continue
        if q not in out:
            out.append(q)
    return out[:keep]


# ------------------------------------------------------------------------------------------------- models ---
class HFModel:
    """A Hugging Face chat model, greedy, batched. Big ones are loaded in 4-bit to fit a 16 GB Kaggle GPU."""

    def __init__(self, name, batch=24):
        sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/talker")
        from teacher_chats import load_teacher, chat_prompt
        self.tok, self.model = load_teacher(name)
        self.chat_prompt = chat_prompt
        self.batch = batch
        self.name = name

    def ask(self, prompts, max_new=32):
        import torch
        out = []
        for i in range(0, len(prompts), self.batch):
            chunk = [self.chat_prompt(self.tok, p) for p in prompts[i:i + self.batch]]
            enc = self.tok(chunk, return_tensors="pt", padding=True, add_special_tokens=False).to(self.model.device)
            with torch.no_grad():
                gen = self.model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=self.tok.pad_token_id)
            out += self.tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)
        return [re.sub(r"(?s)<think>.*?</think>", "", o).strip() for o in out]


# ------------------------------------------------------------------------------------------------- shelf ---
def load_shelf(path):
    """The phone's debunked shelf export -> {(thing, kind): [wrong values]} and the pairs to skip."""
    if not path:
        return {}, set()
    with open(path) as f:
        data = json.load(f)
    entries = data.get("debunked", data) if isinstance(data, dict) else data
    wrong, skip = {}, set()
    for e in entries:
        key = (e["thing"], e["kind"])
        if e.get("wrong"):
            wrong.setdefault(key, []).append(e["wrong"])
        if e.get("skip"):
            skip.add(key)
    return wrong, skip


# ------------------------------------------------------------------------------------------- known facts ---
DONE_NAME = "leech-done.txt"


def load_known(paths):
    """
    thing|kind pairs that don't need asking again, from any of: the phone's "Export for leech" file (its "known"
    list: what the bank and the pile already have), an earlier run's leech.json (its cards and debunked facts), or
    an earlier run's leech-done.txt (every pair it asked, one "thing|kind" per line).
    """
    known = set()
    for path in paths:
        try:
            if path.endswith(".txt"):
                with open(path) as f:
                    rows = [l.strip() for l in f]
            else:
                with open(path) as f:
                    data = json.load(f)
                rows = []
                if isinstance(data, dict):
                    rows += list(data.get("known", []))
                    rows += [f"{c['thing']}|{c['kind']}" for c in data.get("cards", []) + data.get("debunked", [])]
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"  couldn't read {path}: {e}", flush=True)
            continue
        for r in rows:
            if isinstance(r, str) and "|" in r:
                t, k = r.split("|", 1)
                if t.strip() and k.strip():
                    known.add((t.strip().lower(), k.strip().lower()))
    return known


def find_inputs(root="/kaggle/input"):
    """
    Files under [root] the leech can use without a setting: an exported shelf (verax-debunked*.json), earlier
    runs' leech.json and leech-done.txt. On Kaggle, add the last run's output (Add data → Your Work) or the
    phone's export (Add data → Upload), and the next run finds them. Returns (shelf files, known files).
    """
    import os
    shelves, known = [], []
    if not os.path.isdir(root):
        return shelves, known
    for d, _, files in os.walk(root):
        for f in sorted(files):
            p = os.path.join(d, f)
            if f.startswith("verax-debunked") and f.endswith(".json"):
                shelves.append(p)
                known.append(p)
            elif (f.startswith("leech") and f.endswith(".json")) or f == DONE_NAME:
                known.append(p)
    return shelves, known


def merge_shelves(paths):
    wrong, skip = {}, set()
    for p in paths:
        try:
            w, s = load_shelf(p)
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"  couldn't read shelf {p}: {e}", flush=True)
            continue
        for k, v in w.items():
            wrong.setdefault(k, []).extend(v)
        skip |= s
    return wrong, skip


def new_seed():
    import random
    return random.SystemRandom().randrange(1, 10 ** 9)


LETTERS = "abcdefghiklmnoprstw"   # starting letters common enough to give a list


def pick_things(topic, gemma, wiki, known, n, rng):
    """
    This run's things for a topic: Gemma's lists and the random Wikidata pool together, minus what's known,
    in a random order (so a time cut or the cap doesn't always keep the same ones).
    """
    pool = list(dict.fromkeys(gemma + wiki))
    fresh = [t for t in pool if (t, topic.kind) not in known]
    rng.shuffle(fresh)
    return fresh[:n], len(pool) - len(fresh)


# -------------------------------------------------------------------------------------------------- main ---
def run(model, topics, n_things=60, shelf=None, minutes=600, log=print, lookup=sources.lookup,
        seed=None, known=None, pool=sources.pool, wiki_share=0.5, fresh=None):
    """
    [seed] picks this run's topic order, list letters and Wikidata things (None = the old fixed run: same topics,
    same order, Gemma's lists only). [known] is the thing|kind pairs to skip (the bank, the pile, earlier runs).
    [wiki_share] of each topic's things may come from Wikidata's random pool.
    """
    import random
    wrong_before, skip = shelf or ({}, set())
    known = set(known or ()) | set(skip)
    rng = random.Random(seed) if seed is not None else None
    topics = list(topics)
    if rng:
        rng.shuffle(topics)
    # fill topics (empty kinds from the phone) first, so a time cut never skips them
    topics = [t for t in topics if t.soft] + [t for t in topics if not t.soft]
    t0 = time.time()
    cards, debunked, kinds, report, unsure, asked_all = [], [], {}, [], [], []
    for topic in topics:
        if (time.time() - t0) / 60 > minutes:
            log(f"time's up before {topic.id}")
            break
        st = Counter()
        if rng is None:
            things = things_from(model.ask(list_prompts(topic, n_things), max_new=8 * n_things))[:n_things]
            st["things"] = len(things)
            asked = [t for t in things if (t, topic.kind) not in known]
            st["skipped"] = len(things) - len(asked)
        else:
            avoid = sorted({t for t, k in known if k == topic.kind})
            rng.shuffle(avoid)
            letters = "".join(sorted(rng.sample(LETTERS, 5)))
            gemma = things_from(model.ask(list_prompts(topic, n_things, avoid, letters), max_new=8 * n_things))
            wiki = pool(topic, int(n_things * wiki_share) + 10, rng.randrange(10 ** 9)) if pool and wiki_share > 0 else []
            asked, st["skipped"] = pick_things(topic, gemma, wiki, known, n_things, rng)
            st["things"] = len(asked)
            st["from wikidata"] = sum(t in wiki and t not in gemma for t in asked)
            if not asked:
                log(f"{topic.id}: nothing new this time ({st['skipped']} already known)")
                report.append({"topic": topic.id, **st})
                continue
        asked_all += [f"{t}|{topic.kind}" for t in asked]
        prompts = [p for t in asked for p in fact_prompts(topic, t)]
        replies = model.ask(prompts, max_new=24)
        agreed = {}
        for i, t in enumerate(asked):
            raw = replies[3 * i:3 * i + 3]
            verdict, a = agree(topic, [answer(topic, r) for r in raw])
            st[verdict] += 1
            if verdict == "unknown" and len(unsure) < 200 and sum(u["topic"] == topic.id for u in unsure) < 4:
                unsure.append({"topic": topic.id, "thing": t, "answers": [r.strip()[:60] for r in raw]})
            if verdict == "agree":
                agreed[t] = (a, raw)
            elif verdict == "disagree":
                debunked.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "wrong": " | ".join(show(topic, x) for x in a),
                                 "right": "", "why": "Gemma gave different answers when asked 3 ways, so it was guessing",
                                 "source": "", "answers": [r.strip()[:60] for r in raw], "how": "bluff"})
        src = lookup(topic, list(agreed)) if agreed else {}
        for t, (a, raw) in agreed.items():
            value = show(topic, a)
            if any(value == w or (topic.type == "text" and same_text(value, w)) for w in wrong_before.get((t, topic.kind), [])):
                st["known wrong"] += 1
                continue
            s = src.get(t)
            if s and matches_source(topic, a, s):
                st["cross-checked"] += 1
                cards.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "value": value, "checked": True,
                              "source": s["source"], "answers": [r.strip()[:60] for r in raw], **({"fill": True} if topic.soft else {})})
            elif s and topic.soft:
                # a free-text kind: the source may only spell it differently, so it's a note, not a clash
                st["source differs"] += 1
                cards.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "value": value, "checked": False,
                              "source": "", "answers": [r.strip()[:60] for r in raw], "fill": True,
                              "note": f"Drafted to fill an empty kind. Gemma said this all 3 ways; "
                                      f"{s['source'].split()[0].capitalize()} says {source_value(topic, s)}."})
            elif s:
                st["clash"] += 1
                right = source_value(topic, s)
                debunked.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "wrong": value, "right": right,
                                 "why": f"Gemma said {value} all 3 ways, but {s['source'].split()[0].capitalize()} says {right}. One of them is wrong",
                                 "source": s["source"], "answers": [r.strip()[:60] for r in raw], "how": "clash"})
            else:
                st["no source"] += 1
                card = {"thing": t, "kind": topic.kind, "zone": topic.zone, "value": value, "checked": False,
                        "source": "", "answers": [r.strip()[:60] for r in raw]}
                if topic.soft:
                    card.update(fill=True, note="Drafted to fill an empty kind. Gemma said this all 3 ways, but no source could check it.")
                cards.append(card)
        if topic.kind not in kinds and not topic.soft:   # a fill kind already has tiny's own wordings
            kinds[topic.kind] = parse_wordings(model.ask([wording_prompt(topic)], max_new=400)[0], topic=topic)
        row = {"topic": topic.id, **st}
        report.append(row)
        log(f"{topic.id}: {dict(st)} · {(time.time() - t0) / 60:.1f} min")
    return {"cards": cards, "debunked": debunked, "kinds": kinds, "report": report, "unsure": unsure,
            "seed": seed, "asked": asked_all, "known_before": len(known)}


def done_list(res, known=()):
    """The done-list for the next run: everything known before plus everything asked now, one thing|kind a line."""
    rows = {f"{t}|{k}" for t, k in known} | set(res.get("asked", []))
    return "\n".join(sorted(rows)) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--model", default="google/gemma-4-12B-it")
    ap.add_argument("--topics", default="all")
    ap.add_argument("--things", type=int, default=60)
    ap.add_argument("--debunked", default="")
    ap.add_argument("--minutes", type=float, default=600)
    ap.add_argument("--batch", type=int, default=24)
    ap.add_argument("--seed", type=int, default=0, help="0 = a new random seed; -1 = the old fixed run")
    ap.add_argument("--known", nargs="*", default=[], help="files of facts to skip: phone export, old leech.json, leech-done.txt")
    ap.add_argument("--fill", action="store_true", help="also fill the empty kinds listed in a phone export (--known)")
    a = ap.parse_args(argv)
    seed = None if a.seed < 0 else (a.seed or new_seed())
    known = load_known(a.known + ([a.debunked] if a.debunked else []))
    model = HFModel(a.model, a.batch)
    fills = fill.fill_topics(model, fill.load_wanted(a.known)) if a.fill else []
    res = run(model, fills + (pick(a.topics) if a.topics else []), a.things, load_shelf(a.debunked), a.minutes, seed=seed, known=known)
    with open(a.out.rsplit("/", 1)[0] + "/" + DONE_NAME if "/" in a.out else DONE_NAME, "w") as f:
        f.write(done_list(res, known))
    out = {"format": FORMAT, "model": a.model, "made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **res}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"wrote {a.out}: {len(res['cards'])} cards ({sum(c['checked'] for c in res['cards'])} cross-checked), "
          f"{len(res['debunked'])} for the debunked shelf, practice wordings for {len(res['kinds'])} kinds")


if __name__ == "__main__":
    main()
