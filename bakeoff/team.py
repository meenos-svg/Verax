"""
Tiny's side of team mode on Kaggle, for the bake-off. The phone writes the instructions (the pack's "team_system"),
so only the asks a talker writes mid-answer ("[tiny: iron density]") are answered here, from the bank in the pack,
the way field-brain's Team.kt answers them. There are no hands on Kaggle: a "[hand: ...]" is left as text.
"""
import re

ASK_CAP = 3
SHELF_CAP = 6
TAG = re.compile(r"\[(tiny|hand)\s*:\s*([^\]\n]{1,120})]", re.I)
PLACEHOLDERS = {"thing kind", "name input", "thing", "name"}
SKIP = {"of", "the", "a", "an", "for", "about", "on"}


class Bank:
    """The pack's bank: index (word -> shelf) and shelves (shelf -> {kind: value})."""

    def __init__(self, pack):
        self.index = pack.get("index", {})
        self.shelves = pack.get("shelves", {})
        self.dont_know = pack.get("dont_know", "i do not know that")

    def lookup(self, thing, kind):
        """(thing, kind, value or None), as Team.lookup: the thing or its plural, the kind or its plural."""
        t, k = thing.strip().lower(), kind.strip().lower()
        shelf = self.index.get(t)
        if shelf is None:
            return t, k, None
        cards = self.shelves.get(shelf, {})
        use = k[:-1] if k not in cards and k.endswith("s") and k[:-1] in cards else k
        return shelf, use, cards.get(use)

    def shelf(self, thing):
        """A thing's whole shelf, up to SHELF_CAP cards: [(thing, kind, value)]; one unknown when nothing is filed."""
        t = thing.strip().lower()
        shelf = self.index.get(t) or (self.index.get(t[:-1]) if t.endswith("s") else self.index.get(t + "s"))
        if shelf is None:
            return [(t, "", None)]
        cards = self.shelves.get(shelf, {})
        if not cards:
            return [(shelf, "", None)]
        return [(shelf, k, cards[k]) for k in sorted(cards)[:SHELF_CAP]]


def in_code(text, at):
    pre = text[:at]
    if pre.count("```") % 2 == 1:
        return True
    return pre.replace("```", "").count("`") % 2 == 1


def first_ask(text):
    """The first tiny ask in text: (tag, thing, kind) or None. Hand asks are never answered here."""
    for m in TAG.finditer(text):
        if in_code(text, m.start()) or m.group(1).lower() != "tiny":
            continue
        raw = m.group(2).strip().lower()
        if raw in PLACEHOLDERS:
            continue
        ws = [w for w in raw.split() if w not in SKIP]
        if not ws:
            continue
        return m.group(0), ws[0], " ".join(ws[1:])
    return None


def line(bank, thing, kind, value):
    name = thing if not kind else f"{thing} {kind}"
    return f"{name}: {value if value is not None else bank.dont_know}"


def answer(bank, tag, thing, kind):
    """What the hands say back, as the talker reads it (Team.resultLine / Team.shelfLine)."""
    if not kind:
        fs = bank.shelf(thing)
        if all(v is None for _, _, v in fs):
            return (f"{tag} -> tiny has no cards on {fs[0][0] if fs else 'that'}. Answer from what you know, "
                    "and don't say tiny gave you facts on it."), fs
        return f"{tag} -> tiny says: " + "; ".join(line(bank, *f) for f in fs if f[2] is not None), fs
    parts = kind.split()
    a = bank.lookup(thing, parts[-1])
    if a[2] is None and len(parts) == 1:
        b = bank.lookup(kind, thing)
        if b[2] is not None:
            a = b
    note = " (no card: don't guess it)" if a[2] is None else ""
    return f"{tag} -> tiny says: {line(bank, *a)}{note}", [a]


def carry_on(asked, so_far, results):
    return (f"{asked}\n\n(You already started your answer:\n{so_far or '(nothing yet)'}\n)\nResults:\n" + "".join(r + "\n" for r in results) +
            "Carry on your answer from where you stopped, using these results exactly. Don't repeat what you already wrote, "
            "and don't write the [tiny: …] or [hand: …] line again.")


def _key(l):
    k = re.sub(r"\s+", " ", l.strip().lower())
    return k if len(k) >= 12 else None


def fresh(so_far, more):
    had = {k for k in map(_key, so_far.splitlines()) if k}
    ls = more.splitlines()
    skip = next((i for i, l in enumerate(ls) if l.strip() and (_key(l) is None or _key(l) not in had)), len(ls))
    return "\n".join(ls[skip:])


def join(a, b):
    return b if not a else a if not b else a + "\n" + b.lstrip()


def hide_tags(text):
    """Tiny asks left in the reply are taken out (as Team.hideTags); tags in code stay."""
    drop = [m for m in TAG.finditer(text) if not in_code(text, m.start()) and
            (m.group(1).lower() == "tiny" or m.group(2).strip().lower() in PLACEHOLDERS)]
    for m in reversed(drop):
        text = text[:m.start()] + text[m.end():]
    if not drop:
        return text
    out = [re.sub(r" +([.,;:!?])", r"\1", re.sub(r"(?<=\S) {2,}", " ", l)).rstrip() for l in text.splitlines()]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


class Turn:
    """One answer being written in team mode: the talker writes, stops at an ask, tiny answers, it carries on."""

    def __init__(self, prompt, bank):
        self.prompt, self.bank = prompt, bank
        self.so_far, self.results, self.seen = "", [], set()
        self.asks, self.done, self.facts = 0, False, []
        self.next_prompt = prompt

    def feed(self, written):
        """Takes what the talker wrote for next_prompt. Sets done, or a new next_prompt carrying tiny's answer."""
        hit = first_ask(written) if self.asks < ASK_CAP else None
        if hit is None:
            self.so_far = join(self.so_far, fresh(self.so_far, written))
            self.done = True
            return
        tag = hit[0]
        self.so_far = join(self.so_far, fresh(self.so_far, written[:written.index(tag)].rstrip()))
        key = re.sub(r"\s+", " ", tag.lower())
        if key in self.seen:  # the same ask again: finish on what it has
            self.done = True
            return
        self.seen.add(key)
        self.asks += 1
        res, fs = answer(self.bank, *hit)
        self.facts += fs
        self.results.append(res)
        self.next_prompt = carry_on(self.prompt, self.so_far, self.results)

    def text(self):
        return hide_tags(self.so_far)
