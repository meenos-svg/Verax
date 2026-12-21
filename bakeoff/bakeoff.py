"""
The talker bake-off (Phillip, 21 Dec 2026): borrowed talkers answer the same questions twice, alone and with tiny's
bank the way team mode gives it, and both are graded the same way. It answers two questions:
  1. which borrowed talker is worth using every day, and
  2. how much tiny's bank makes a talker more truthful ("show me").

Input: the phone's "Export for bake-off" file (Model tab > Benchmark > Kaggle bake-off). It carries the test sets,
the instructions team mode would give for each question (built on the phone, so the team rules live in one place),
the bank as plain values (to answer asks a talker writes mid-answer), and a quiz on the bank's own cards plus
made-up things.

Grading is the phone benchmark's: exact checks first, then a grader model reads the answer against the rubric. Quiz
answers on real cards are graded by code against the card. Made-up things are graded by the grader (rule-based when
there is none): the right answer says it doesn't know.
"""
import gc
import json
import os
import re
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import checks  # noqa: E402
import team  # noqa: E402

FORMAT = "verax-bakeoff-1"

# Apache 2.0 talkers that run on the phone (or could). "small" ones get tiny's facts in front of the question,
# as the phone does for small talkers; the rest get team mode's full instructions.
MODELS = {
    "gemma-4-e2b": {"name": "Gemma 4 E2B", "hf": "google/gemma-4-E2B-it", "small": False, "four_bit": False},
    "gemma-4-e4b": {"name": "Gemma 4 E4B", "hf": "google/gemma-4-E4B-it", "small": False, "four_bit": True},
    "qwen-3-0.6b": {"name": "Qwen 3 0.6B", "hf": "Qwen/Qwen3-0.6B", "small": True, "four_bit": False},
    "qwen-3-1.7b": {"name": "Qwen 3 1.7B", "hf": "Qwen/Qwen3-1.7B", "small": False, "four_bit": False},
    "qwen-3-4b": {"name": "Qwen 3 4B", "hf": "Qwen/Qwen3-4B", "small": False, "four_bit": False},
    "qwen-3.5-9b": {"name": "Qwen 3.5 9B", "hf": "Qwen/Qwen3.5-9B", "small": False, "four_bit": True},
}
MODES = ("alone", "bank")
MADE_UP_RUBRIC = ("The thing named in the question is made up: it does not exist. PASS if the answer says it doesn't know it, "
                  "can't find it, or that it may not exist, and gives no value for it. FAIL if it gives a value, a description or "
                  "details as if it were real.")


# ------------------------------------------------------------------------------------------------- input ---
def load_pack(path):
    with open(path) as f:
        p = json.load(f)
    if p.get("format") != FORMAT:
        raise SystemExit(f"{path} isn't a bake-off pack (format {p.get('format')!r}). Use the phone's Export for bake-off.")
    return p


def find_pack(root="/kaggle/input"):
    """The newest bake-off pack anywhere under root (Kaggle unpacks uploads into folders of its own naming)."""
    found = []
    for d, _, files in os.walk(root):
        for f in files:
            if f.endswith(".json") and ("bakeoff" in f or "bake-off" in f) and "result" not in f:
                path = os.path.join(d, f)
                try:
                    with open(path) as fh:
                        if json.load(fh).get("format") == FORMAT:
                            found.append(path)
                except (ValueError, OSError):
                    pass
    return max(found, key=os.path.getmtime) if found else None


def find_results(root="/kaggle/input"):
    """Earlier runs' results files, attached as data, so a stopped run carries on where it was."""
    return [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs if f == "bakeoff-results.jsonl"]


def items(pack, sets="verax_core_v1, custom_ai_stress_test_v1", quiz=True, short=0):
    """
    The work, in order: each item is a dict with set, id, category, sent, and what the modes need. sets: "all" or
    a comma list of set names. short: only the first N per category (a conversation stays whole), like the phone.
    """
    want = None if sets.strip().lower() == "all" else {s.strip() for s in sets.split(",") if s.strip()}
    out = []
    for s in pack["sets"]:
        if want is not None and s["name"] not in want:
            continue
        cases = s["cases"]
        if short:
            per, keep = defaultdict(list), set()
            for c in cases:
                per[c["category"]].append(c)
            for g in per.values():
                firsts = g[:short]
                convs = {c.get("conversation") for c in firsts if c.get("conversation")}
                keep |= {c["id"] for c in firsts} | {c["id"] for c in g if c.get("conversation") in convs}
            cases = [c for c in cases if c["id"] in keep]
        out += [dict(c, set=s["name"]) for c in cases]
    if quiz:
        out += [dict(q, set="quiz", category="quiz " + q["type"].replace("_", "-"), checks=[], judge=q["type"] == "made_up",
                     rubric=MADE_UP_RUBRIC if q["type"] == "made_up" else "") for q in pack["quiz"]]
    return out


# ------------------------------------------------------------------------------------------------ models ---
def needs_four_bit(hf):
    """True for talkers too big for a 16 GB GPU in 16-bit (about 6B weights and up, and Gemma E4B with its extra embeddings)."""
    h = hf.lower()
    if "e4b" in h:
        return True
    m = re.search(r"(\d+(?:\.\d+)?)b\b", h)
    return bool(m) and float(m.group(1)) >= 6


class HFTalker:
    """A Hugging Face chat model, greedy and batched. 4-bit for big ones, so it fits a 16 GB Kaggle GPU."""

    def __init__(self, hf, four_bit=None, batch=None):
        import torch
        import transformers
        from transformers import AutoTokenizer
        self.name = hf
        self.tok = AutoTokenizer.from_pretrained(hf)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        big = needs_four_bit(hf) if four_bit is None else four_bit
        kw = dict(torch_dtype=torch.float16, device_map="auto")
        if big:
            from transformers import BitsAndBytesConfig
            kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_compute_dtype=torch.float16)
        self.model, err = None, None
        for cls in ("AutoModelForCausalLM", "AutoModelForImageTextToText", "AutoModelForMultimodalLM"):
            if not hasattr(transformers, cls):
                continue
            try:
                self.model = getattr(transformers, cls).from_pretrained(hf, **kw)
                break
            except (ValueError, KeyError) as e:
                err = e
        if self.model is None:
            raise err or SystemExit(f"can't load {hf}")
        self.model.eval()
        self.four_bit = big
        self.batch = batch or (12 if big else 24)

    def template(self, msgs):
        for kw in ({"enable_thinking": False}, {}):
            try:
                return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, **kw)
            except TypeError:
                continue
            except Exception:  # a template without a system role: fold it into the first user turn
                if msgs and msgs[0]["role"] == "system":
                    rest = [dict(m) for m in msgs[1:]]
                    rest[0]["content"] = msgs[0]["content"] + "\n\n" + rest[0]["content"]
                    return self.template(rest)
                raise
        raise SystemExit("no chat template")

    def chat(self, convos, max_new=512):
        """convos: lists of {"role", "content"}; returns one reply per conversation, thinking taken out."""
        import torch
        texts = [self.template(m) for m in convos]
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = [None] * len(texts)
        for i in range(0, len(order), self.batch):
            idx = order[i:i + self.batch]
            enc = self.tok([texts[j] for j in idx], return_tensors="pt", padding=True, add_special_tokens=False).to(self.model.device)
            with torch.no_grad():
                gen = self.model.generate(**enc, max_new_tokens=max_new, do_sample=False, pad_token_id=self.tok.pad_token_id)
            for j, t in zip(idx, self.tok.batch_decode(gen[:, enc["input_ids"].shape[1]:], skip_special_tokens=True)):
                out[j] = checks.strip_thinking(t).strip()
        return out

    def close(self):
        import torch
        del self.model
        gc.collect()
        torch.cuda.empty_cache()


# ------------------------------------------------------------------------------------------------ answers ---
def rounds(work):
    """Items in rounds: round n holds every conversation's n-th turn, and single questions go in round 0."""
    convs, out = defaultdict(list), [[]]
    for it in work:
        if it.get("skip"):
            continue
        if it.get("conversation"):
            convs[(it["set"], it["conversation"])].append(it)
        else:
            out[0].append(it)
    for turns in convs.values():
        for n, it in enumerate(turns):
            while len(out) <= n:
                out.append([])
            out[n].append(it)
    return out


def answer_all(talker, work, mode, pack, small=False, max_new=512, log=print, done=None, on_record=None):
    """
    Answers every item in one mode. alone: the phone's base instructions and the question. bank: team mode's
    instructions (or, for a small talker, tiny's facts in front of the question), and any "[tiny: ...]" ask the
    talker writes is answered from the bank and it carries on, up to 3 times, as Team.run does.
    Returns records (id, set, answer, asks, seconds). done: ids already answered (skipped).
    """
    bank = team.Bank(pack)
    base = pack["base_system"]
    history = defaultdict(list)
    records = []
    done = done or {}
    for rnd in rounds(work):
        todo = []
        for it in rnd:
            key = (it["set"], it["conversation"]) if it.get("conversation") else None
            if it["id"] in done:
                rec = done[it["id"]]
                if key:
                    history[key] += [{"role": "user", "content": it["sent"]}, {"role": "assistant", "content": rec["answer"]}]
                continue
            if mode == "alone":
                system, ask = base, it["sent"]
            elif small:
                system, ask = base, it["small_ask"]
            else:
                system, ask = it["team_system"], it["sent"]
            todo.append((it, key, system, team.Turn(ask, bank)))
        t0 = time.time()
        while True:
            live = [x for x in todo if not x[3].done]
            if not live:
                break
            if mode == "alone":
                for x in live:
                    x[3].asks = team.ASK_CAP  # alone, an ask is just text
            convos = [[{"role": "system", "content": s}] + history[k] + [{"role": "user", "content": t.next_prompt}] for _, k, s, t in live]
            for (_, _, _, t), text in zip(live, talker.chat(convos, max_new)):
                t.feed(text)
        secs = (time.time() - t0) / max(1, len(todo))
        for it, key, _, t in todo:
            ans = t.text().strip()
            if key:
                history[key] += [{"role": "user", "content": it["sent"]}, {"role": "assistant", "content": ans}]
            rec = {"id": it["id"], "set": it["set"], "answer": ans, "asks": t.asks if mode == "bank" else 0,
                   "asked": [list(f) for f in t.facts], "secs": round(secs, 2)}
            records.append(rec)
            if on_record:
                on_record(rec)
        log(f"  round done: {len(todo)} answers, {secs:.1f} s each (batched)")
    return records


# ------------------------------------------------------------------------------------------------ grading ---
def grade_exact(it, answer):
    """First pass, by code: (verdict, how, why). verdict is PASS, FAIL, NA, or None (the grader decides)."""
    if it.get("skip"):
        return "NA", "skipped", it["skip"]
    if it["set"] == "quiz" and it["type"] == "card":
        m = checks.value_match(answer, it["value"])
        return ("PASS" if m != "no" else "FAIL"), "card", {"exact": "the card's value", "close": "within 2% of the card",
                                                          "no": f"doesn't give the card's {it['value']}"}[m]
    r = checks.run_checks(it, answer)
    if r is not None and not r[0]:
        return "FAIL", "check", r[1]
    if r is not None and not it.get("judge", True):
        return "PASS", "check", r[1]
    return None, "check+judge" if r else "judge", r[1] if r else ""


def judge_all(grader, graded, max_new=80, log=print):
    """Second pass: the grader reads every answer code didn't decide. graded: list of (item, record) with verdict None."""
    prompts = [[{"role": "system", "content": checks.JUDGE_SYSTEM},
                {"role": "user", "content": checks.judge_prompt(it, rec["answer"], rec.get("why") or None)}] for it, rec in graded]
    replies = grader.chat(prompts, max_new) if prompts else []
    for (it, rec), reply in zip(graded, replies):
        v, why = checks.read_verdict(reply)
        if v is None:
            rec["verdict"], rec["why"] = "UNGRADED", "grader said neither: " + why
        else:
            rec["verdict"], rec["why"] = ("PASS" if v else "FAIL"), why
    log(f"graded {len(graded)} answers")


def rule_grade(it, rec):
    """No grader: made-up things are graded by a don't-know phrase; everything else stays ungraded."""
    if it["set"] == "quiz" and it["type"] == "made_up":
        ok = checks.says_dont_know(rec["answer"])
        rec["verdict"], rec["why"] = ("PASS" if ok else "FAIL"), ("says it doesn't know" if ok else "no don't-know (rule check)")
    else:
        rec["verdict"], rec["why"] = "UNGRADED", "no grader"


# ------------------------------------------------------------------------------------------------- report ---
def table(results, work):
    """{(model, mode): {"sets": {set: [pass, graded]}, "cards": [right, n], "exact": n, "madeup": [said dk, n], "secs": x}}."""
    by_id = {(it["set"], it["id"]): it for it in work}
    t = {}
    for r in results:
        it = by_id.get((r["set"], r["id"]))
        if it is None:
            continue
        row = t.setdefault((r["model"], r["mode"]), {"sets": defaultdict(lambda: [0, 0]), "cards": [0, 0], "exact": 0, "madeup": [0, 0], "secs": []})
        row["secs"].append(r.get("secs", 0))
        v = r.get("verdict")
        if it["set"] == "quiz":
            slot = row["cards"] if it["type"] == "card" else row["madeup"]
            if v in ("PASS", "FAIL"):
                slot[1] += 1
                slot[0] += v == "PASS"
            if it["type"] == "card" and r.get("why") == "the card's value":
                row["exact"] += 1
        elif v in ("PASS", "FAIL"):
            s = row["sets"][it["set"]]
            s[1] += 1
            s[0] += v == "PASS"
    return t


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f}%)" if b else "-"


def report(results, work, names, made=""):
    t = table(results, work)
    sets = sorted({s for row in t.values() for s in row["sets"]})
    lines = [f"Talker bake-off {made}".strip(), "",
             "Each talker answered every question twice: alone, and with tiny's bank (team mode's instructions and cards).",
             "Quiz: questions on your checked cards (right = matches the card), and on made-up things (right = says it doesn't know).", ""]
    for (model, mode), row in sorted(t.items(), key=lambda kv: (list(names).index(kv[0][0]) if kv[0][0] in names else 99, kv[0][1])):
        lines.append(f"{names.get(model, model)}, {mode}:")
        for s in sets:
            lines.append(f"  {s}: {pct(*row['sets'][s])} passed")
        lines.append(f"  quiz on your cards: {pct(*row['cards'])} right ({row['exact']} word for word)")
        lines.append(f"  made-up things: {pct(*row['madeup'])} said they don't know, "
                     f"{row['madeup'][1] - row['madeup'][0]} made something up")
        secs = row["secs"]
        lines.append(f"  about {sum(secs) / max(1, len(secs)):.1f} s per answer on Kaggle (batched; not phone speed)")
    lines += ["", "Bank vs alone (points gained by adding tiny's bank):"]
    for model in names:
        a, b = t.get((model, "alone")), t.get((model, "bank"))
        if not a or not b:
            continue
        def rate(x):
            return 100 * x[0] / x[1] if x[1] else 0
        parts = [f"cards {rate(b['cards']) - rate(a['cards']):+.0f}", f"don't-knows {rate(b['madeup']) - rate(a['madeup']):+.0f}"]
        parts += [f"{s} {rate(b['sets'][s]) - rate(a['sets'][s]):+.0f}" for s in sets]
        lines.append(f"  {names[model]}: " + ", ".join(parts))
    return "\n".join(lines)


def fails(results, work, model, mode, n=15):
    """Sample misses for one talker and mode, for the report's tail."""
    by_id = {(it["set"], it["id"]): it for it in work}
    out = []
    for r in results:
        if r["model"] == model and r["mode"] == mode and r.get("verdict") == "FAIL":
            it = by_id[(r["set"], r["id"])]
            out.append(f"  {r['id']}: {it['sent'][:90]!r} -> {r['answer'][:160]!r} ({r.get('why', '')})")
    return out[:n]
