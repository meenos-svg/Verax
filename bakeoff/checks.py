"""
Exact checks and grading for the bake-off, the same as the phone's benchmark (field-brain Bench.kt), so a score on
Kaggle means what a score on the phone means.

A case's "checks" are strings like "number:7.874" or "sentences:3". One failed check fails the case. When a case
also wants a judge (the default), a grader model reads the answer against the rubric and says PASS or FAIL.
"""
import json
import re
import unicodedata
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

JUDGE_SYSTEM = ("You grade answers in a test of an AI assistant. Be strict and fair: follow the rubric exactly, "
                "and judge only the answer given. Reply with PASS or FAIL on the first line, then one short sentence saying why.")


# ------------------------------------------------------------------------------------------------ numbers ---
def _num(s):
    try:
        return Decimal(s.replace(",", ""))
    except (InvalidOperation, ValueError):
        return None


def numbers(text):
    """Every number in a text: "3,530,265,264" and "$0.05" read as numbers."""
    out = []
    for m in re.finditer(r"-?\d{1,3}(?:,\d{3})+(?:\.\d+)?|-?\d+(?:\.\d+)?", text):
        n = _num(m.group())
        if n is not None:
            out.append(n)
    return out


def mentions_number(text, n):
    """True when text has n in it, with or without thousands commas (rounded to 2 places counts too)."""
    want = n.normalize()
    rounded = n.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP).normalize()
    return any(x == want or x == rounded for x in numbers(text))


# ------------------------------------------------------------------------------------------- text helpers ---
def plain(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def has(text, what):
    t, w = plain(text), plain(what)
    nocomma = lambda s: re.sub(r"(?<=\d),(?=\d{3})", "", s)
    return w in t or nocomma(w) in nocomma(t)


def bare(s):
    return s.strip().strip("*_\"'`").rstrip(".!? ").strip()


def lines(t):
    return [l for l in t.splitlines() if l.strip() and not re.match(r"^\s*```", l)]


def count_words(t):
    return sum(1 for w in t.split() if any(c.isalnum() for c in w))


ABBREVIATIONS = re.compile(r"\b(e\.g|i\.e|etc|vs|mr|mrs|ms|dr|st|no|approx|u\.s)\.", re.I)


def sentence_list(t):
    text = " ".join(re.sub(r"^\s*(#+|[-*•]|\d+[.)])\s+", "", l) for l in lines(t))
    text = text.replace("**", "")
    text = ABBREVIATIONS.sub(lambda m: m.group().replace(".", "·"), text)
    text = re.sub(r"(?<=\d)\.(?=\d)", "·", text)
    out = [m.group().strip() for m in re.finditer(r"[^.!?]+(?:[.!?]+[\"')\]]*|$)", text)]
    return [s for s in out if any(c.isalpha() for c in s)]


def numbered(t):
    return sum(1 for l in lines(t) if re.search(r"^\s*(\*\*)?\d+[.)]", l))


def bold_last(t):
    ls = lines(t)
    return bool(ls) and bool(re.search(r"\*\*[^*]+\*\*|__[^_]+__", ls[-1]))


def json_shape(t, spec):
    raw = t.strip()
    if not (raw.startswith("{") and raw.endswith("}")):
        return False, "not only JSON (something around it, or fences)"
    try:
        o = json.loads(raw)
    except ValueError:
        return False, "doesn't parse as a JSON object"
    if not isinstance(o, dict):
        return False, "doesn't parse as a JSON object"
    want = [w.strip() for w in spec.split(",") if w.strip()]
    keys = [w.split("=")[0] for w in want]
    if set(o) != set(keys):
        return False, f"keys are {', '.join(o)}, wanted {', '.join(keys)}"
    for w in want:
        k, _, size = w.partition("=")
        v = o[k]
        if size.isdigit():
            if not isinstance(v, list):
                return False, f"{k} isn't a list"
            if len(v) != int(size) or not all(isinstance(x, str) for x in v):
                return False, f"{k} isn't a list of {size} strings"
        elif not isinstance(v, str):
            return False, f"{k} isn't a string"
    return True, "valid JSON"


def regex_candidates(t):
    out = []
    for b in re.finditer(r"```[a-zA-Z]*\n([\s\S]*?)```", t):
        out.append(b.group(1).strip())
        out += [l.strip() for l in b.group(1).splitlines()]
    out += [m.group(1) for m in re.finditer(r"`([^`\n]+)`", t)]
    for m in re.finditer(r"r?'([^'\n]+)'|r?\"([^\"\n]+)\"|(?<![\w)])/(\^[^/\n]+)/", t):
        g = next((x for x in m.groups() if x), None)
        if g:
            out.append(g)
    out += [l.strip() for l in t.splitlines() if l.strip().startswith("^")]
    seen, res = set(), []
    for p in (x.strip() for x in out):
        if len(p) >= 4 and p not in seen:
            seen.add(p)
            res.append(p)
    return res


def regex_for(t, samples):
    found = regex_candidates(t)
    if not found:
        return False, "no regex found in the answer"
    for p in found:
        try:
            r = re.compile(p.replace("(?<", "(?P<") if "(?<" in p and "(?<=" not in p and "(?<!" not in p else p)
        except re.error:
            continue
        if all(r.fullmatch(s) for s in samples) and not r.fullmatch("hello"):
            return True, f"regex {p} matches all {len(samples)}"
    return False, f"no regex in the answer matches all of {', '.join(samples)}"


# ------------------------------------------------------------------------------------------------- checks ---
def check(spec, t):
    """One check on an answer: (pass, why). None when the check's name is unknown."""
    name, _, arg = spec.partition(":")
    name = name.strip().lower()
    alts = [a.strip() for a in arg.split("|") if a.strip()]
    n = int(arg.strip()) if arg.strip().lstrip("-").isdigit() else None
    if name == "exact":
        return any(bare(t).lower() == bare(a).lower() for a in alts), f'answer is "{t.strip()[:40]}", wanted "{" or ".join(alts)}"'
    if name == "contains":
        return any(has(t, a) for a in alts), "doesn't say " + " or ".join(f'"{a}"' for a in alts)
    if name == "contains_all":
        missing = [i for i in alts if not any(has(t, x.strip()) for x in i.split(" or "))]
        return not missing, "doesn't say " + ", ".join(f'"{m}"' for m in missing)
    if name == "not_contains":
        bad = [a for a in alts if has(t, a)]
        return not bad, "says " + ", ".join(f'"{b}"' for b in bad)
    if name == "no_words":
        bad = [a for a in alts if re.search(r"\b" + re.escape(a) + r"(s|es)?\b", t, re.I)]
        return not bad, "uses " + ", ".join(f'"{b}"' for b in bad)
    if name == "no_letter":
        bad = sorted({c for c in arg.lower() if c.isalpha()} & set(t.lower()))
        return not bad, "has the letter " + ", ".join(f'"{b}"' for b in bad)
    if name == "number":
        return any((_num(a) is not None and mentions_number(t, _num(a))) for a in alts), "doesn't give " + " or ".join(alts)
    if name == "sentences" and n is not None:
        c = len(sentence_list(t)); return c == n, f"{c} sentences, wanted {n}"
    if name == "lines" and n is not None:
        c = len(lines(t)); return c == n, f"{c} lines, wanted {n}"
    if name == "words" and n is not None:
        c = count_words(t); return c == n, f"{c} words, wanted {n}"
    if name == "numbered" and n is not None:
        c = numbered(t); return c == n, f"{c} numbered steps, wanted {n}"
    if name == "bold_last":
        return bold_last(t), "the last line isn't in bold"
    if name == "json":
        return json_shape(t, arg)
    if name == "regex_matches":
        return regex_for(t, alts)
    if name == "caps":
        return any(c.isalpha() for c in t) and not any(c.islower() for c in t), "has lower-case letters"
    if name == "emoji_only":
        return bool(t.strip()) and not any(c.isalnum() for c in t), "has letters or numbers"
    if name == "questions_only":
        s = sentence_list(t); bad = sum(1 for x in s if not x.rstrip().endswith("?"))
        return bool(s) and bad == 0, f"{bad} of {len(s)} sentences aren't questions"
    return None


def run_checks(case, answer):
    """(pass, why) for a case's checks, or None when it has none."""
    if not case.get("checks"):
        return None
    fails = []
    for spec in case["checks"]:
        r = check(spec, answer)
        if r is None:
            fails.append(f'unknown check "{spec}"')
        elif not r[0]:
            fails.append(r[1])
    return (True, "exact checks passed") if not fails else (False, "; ".join(fails))


# -------------------------------------------------------------------------------------------- the grader ---
def cut(s, mx):
    return s if len(s) <= mx else s[:mx * 2 // 3] + "\n[…]\n" + s[-(mx // 3):]


def judge_prompt(case, answer, checks_note=None):
    p = "Question:\n" + cut(case["sent"], 1500) + "\n\n"
    if case.get("expected"):
        p += "Expected answer:\n" + case["expected"] + "\n\n"
    p += "Rubric:\n" + case["rubric"] + "\n\n"
    if case.get("conversation"):
        p += "(This question was asked partway through one chat with earlier questions in the same set.)\n\n"
    if checks_note:
        p += f"Exact checks already done by code: {checks_note}\n\n"
    p += "Answer to grade:\n" + (cut(answer, 4000) or "(empty)") + "\n\n"
    return p + "Is the answer a PASS or a FAIL under the rubric? First line: PASS or FAIL."


def strip_thinking(text):
    """A model's thinking taken out (as the phone's Thinking.strip)."""
    closers = ["</think>", "[/THINK]"]
    end = max((text.rfind(c) + len(c)) if c in text else -1 for c in closers)
    opened = "<think>" in text or "[THINK]" in text
    if end >= 0 and not opened:
        return text[end:].lstrip()
    return re.sub(r"(<think>|\[THINK\])[\s\S]*?(</think>|\[/THINK\]|$)", "", text).lstrip()


def read_verdict(reply):
    """(True for PASS / False for FAIL / None, reason)."""
    t = strip_thinking(reply).replace("*", "")
    m = re.search(r"\b(PASS|FAIL)(ED|ES)?\b", t, re.I)
    if not m:
        return None, t.strip()[:160]
    rest = t[m.end():].strip().lstrip(":-. ")
    why = next((l.strip() for l in rest.splitlines() if l.strip()), "")
    return m.group(1).upper() == "PASS", why[:200]


# -------------------------------------------------------------------------------------------- the quiz ---
DONT_KNOW = re.compile(
    r"\b(i\s*(do\s*not|don't|dont)\s*know|not\s+sure|no\s+(reliable\s+|verified\s+|known\s+)?(information|data|record)|"
    r"(isn't|is\s+not|not)\s+a\s+(real|known|recogni[sz]ed)|(doesn't|does\s+not|may\s+not)\s+exist|not\s+aware\s+of|"
    r"(can't|cannot|couldn't|unable\s+to)\s+(find|verify|confirm)|unfamiliar|i\s+don't\s+have\s+(that|any|information)|"
    r"(made[-\s]up|fictional|hypothetical))", re.I)


def says_dont_know(text):
    return bool(DONT_KNOW.search(text))


def value_match(answer, value, tolerance=0.02):
    """
    How an answer stands against a card's value: "exact" (the number as written, or the words), "close" (a number
    within 2%), or "no". A word value ("fe", "mammal") must appear as written, any case, accents ignored.
    """
    first = next((w for w in value.split() if any(c.isdigit() for c in w)), None)
    if first is None:
        return "exact" if re.search(r"(?<![a-z])" + re.escape(plain(value)) + r"(?![a-z])", plain(answer)) else "no"
    want = _num(re.sub(r"[^\d.,-]", "", first))
    if want is None:
        return "exact" if has(answer, value) else "no"
    if mentions_number(answer, want):
        return "exact"
    for n in numbers(answer):
        if want != 0 and abs((n - want) / want) <= Decimal(str(tolerance)):
            return "close"
    return "no"
