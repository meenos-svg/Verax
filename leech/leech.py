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
from units import read, convert, fmt, close, DIMS, TEMPS

FORMAT = "verax-leech/1"
RULE = ("Reply with only the answer: {hint}. No sentence, no explanation. "
        "If you don't know, or it doesn't apply, reply UNKNOWN.")
MAX_ASK = 10     # tiny's longest question, in words


# ------------------------------------------------------------------------------------------------ prompts ---
def list_prompts(topic, n):
    return [
        f"List {n} well-known {topic.things}. One per line, each a single common English word in lowercase "
        f"(like: {topic.example}). No numbers, no notes.",
        f"Name {n} {topic.things} that most people have heard of. Write each as one lowercase word on its own line, "
        f"nothing else.",
    ]


def fact_prompts(topic, thing):
    rule = RULE.format(hint=topic.hint or "as short as possible")
    return [q.replace("{t}", thing).replace("{T}", thing.capitalize()) + "\n" + rule for q in topic.ask]


def wording_prompt(topic, n=10):
    return (f"Write {n} different short questions a person might ask to find out the {topic.what} of something. "
            f"Write the word THING where the name of the thing goes. Plain everyday words, lowercase, no numbers, "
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
    """Things on both lists, in the first list's order."""
    a, b = parse_list(replies[0]), set(parse_list(replies[1]))
    return [t for t in a if t in b]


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
    if unknown(raw):
        return None
    if topic.type == "text":
        t = clean_text(raw, topic.cased)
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


def parse_wordings(reply, keep=6):
    """Gemma's practice questions -> tiny shapes with {t}: letters only, 2 to MAX_ASK words, one THING."""
    out = []
    for line in reply.splitlines():
        q = re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", line).strip().strip("\"'“”").lower()
        q = re.sub(r"[?.!,]", "", q)
        q = re.sub(r"\bthings\b", "{t}s", q)
        q = re.sub(r"\bthing\b", "{t}", q)
        ws = q.split()
        if not (2 <= len(ws) <= MAX_ASK) or q.count("{t}") != 1:
            continue
        if not all(re.fullmatch(r"[a-z']+", w) or w in ("{t}", "{t}s") for w in ws):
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


# -------------------------------------------------------------------------------------------------- main ---
def run(model, topics, n_things=60, shelf=None, minutes=600, log=print, lookup=sources.lookup):
    wrong_before, skip = shelf or ({}, set())
    t0 = time.time()
    cards, debunked, kinds, report = [], [], {}, []
    for topic in topics:
        if (time.time() - t0) / 60 > minutes:
            log(f"time's up before {topic.id}")
            break
        st = Counter()
        things = things_from(model.ask(list_prompts(topic, n_things), max_new=8 * n_things))[:n_things]
        st["things"] = len(things)
        asked = [t for t in things if (t, topic.kind) not in skip]
        st["skipped"] = len(things) - len(asked)
        prompts = [p for t in asked for p in fact_prompts(topic, t)]
        replies = model.ask(prompts, max_new=24)
        agreed = {}
        for i, t in enumerate(asked):
            raw = replies[3 * i:3 * i + 3]
            verdict, a = agree(topic, [answer(topic, r) for r in raw])
            st[verdict] += 1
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
                              "source": s["source"], "answers": [r.strip()[:60] for r in raw]})
            elif s:
                st["clash"] += 1
                right = source_value(topic, s)
                debunked.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "wrong": value, "right": right,
                                 "why": f"Gemma said {value} all 3 ways, but {s['source'].split()[0].capitalize()} says {right}",
                                 "source": s["source"], "answers": [r.strip()[:60] for r in raw], "how": "clash"})
            else:
                st["no source"] += 1
                cards.append({"thing": t, "kind": topic.kind, "zone": topic.zone, "value": value, "checked": False,
                              "source": "", "answers": [r.strip()[:60] for r in raw]})
        if topic.kind not in kinds:
            kinds[topic.kind] = parse_wordings(model.ask([wording_prompt(topic)], max_new=300)[0])
        row = {"topic": topic.id, **st}
        report.append(row)
        log(f"{topic.id}: {dict(st)} · {(time.time() - t0) / 60:.1f} min")
    return {"cards": cards, "debunked": debunked, "kinds": kinds, "report": report}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--model", default="google/gemma-4-12B-it")
    ap.add_argument("--topics", default="all")
    ap.add_argument("--things", type=int, default=60)
    ap.add_argument("--debunked", default="")
    ap.add_argument("--minutes", type=float, default=600)
    ap.add_argument("--batch", type=int, default=24)
    a = ap.parse_args(argv)
    model = HFModel(a.model, a.batch)
    res = run(model, pick(a.topics), a.things, load_shelf(a.debunked), a.minutes)
    out = {"format": FORMAT, "model": a.model, "made": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), **res}
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print(f"wrote {a.out}: {len(res['cards'])} cards ({sum(c['checked'] for c in res['cards'])} cross-checked), "
          f"{len(res['debunked'])} for the debunked shelf, practice wordings for {len(res['kinds'])} kinds")


if __name__ == "__main__":
    main()
