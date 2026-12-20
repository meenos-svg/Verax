"""
Fill empty kinds (20 Dec 2026). Page loads leave tiny with lesson kinds that no card in the bank uses yet
("capability", "product", "origin"): tiny learned how the question is worded, but has nothing to answer with. Instead
of dropping them, the phone's "Export for leech" file now lists them under "wanted", each with tiny's own wordings.

For each wanted kind the leech:
1. Asks Gemma what the wordings are about: what kind of things they ask about, what the kind means there, two
   examples, and a shelf (zone) name. Questions that make no sense to Gemma are skipped.
2. Builds a topic from that: tiny's own wordings become the three ways to ask (padded from the meaning if tiny has
   fewer than three), so the "3 ways" bluff test still holds.
3. Runs it like any topic: Gemma lists things, each fact is asked 3 ways, disagreements are caught bluffs.
4. Cross-checks with Wikidata only where the kind has an obvious property (origin = country of origin, ...). A
   free-text kind clashes too easily on spelling, so a mismatch here never goes on the debunked shelf: the card
   comes with a red note that names the source's value instead.

Every card is a draft: it waits in the phone's pile for Phillip's OK, like the rest of the leech. The prompts here are
for Gemma, never training text for Verax.
"""
import json
import re

from topics import Topic, WD

# kinds with a clear Wikidata property, so the answer can be cross-checked (no class: any item with that name)
KIND_PROPS = {
    "origin": "P495",        # country of origin
    "product": "P1056",      # product or material produced
    "products": "P1056",
    "maker": "P176",         # manufacturer
    "manufacturer": "P176",
    "inventor": "P61",       # discoverer or inventor
    "material": "P186",      # made from material
    "founder": "P112",
    "author": "P50",
    "colour": "P462",
    "color": "P462",
}

FILL_ZONE = "general"
MAX_SHAPES = 8               # wordings per kind sent from the phone that are used here
WORD = re.compile(r"^[a-z]{3,20}$")


def load_wanted(paths):
    """
    {kind: [tiny's wordings with {t}]} from the phone's "Export for leech" files (their "wanted" list). Files without
    one (older exports, leech.json, done-lists) give nothing.
    """
    out = {}
    for path in paths:
        if not path.endswith(".json"):
            continue
        try:
            with open(path) as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            print(f"  couldn't read {path}: {e}", flush=True)
            continue
        if not isinstance(data, dict):
            continue
        for w in data.get("wanted", []) or []:
            if not isinstance(w, dict):
                continue
            kind = str(w.get("kind", "")).strip().lower()
            if not WORD.match(kind):
                continue
            shapes = [s.strip().lower() for s in w.get("shapes", []) if isinstance(s, str) and s.count("{t}") == 1]
            have = out.setdefault(kind, [])
            for s in shapes:
                if s not in have:
                    have.append(s)
    return {k: v[:MAX_SHAPES] for k, v in out.items()}


def meta_prompt(kind, shapes):
    qs = "\n".join("- " + s.replace("{t}", "X") for s in (shapes[:4] or [f"what is the {kind} of {{t}}"]))
    return (f"A quiz app asks questions like these, where X is the name of something:\n{qs}\n"
            f"The answer to each is the \"{kind}\" of X.\n"
            "Reply in exactly 4 lines, nothing else:\n"
            "THINGS: what kind of things X usually is, as a plural phrase (like: chemical elements)\n"
            f"MEANS: what \"{kind}\" means for them, in a few words (like: country it comes from)\n"
            "EXAMPLE: two such things that are well known, one lowercase word each, comma-separated\n"
            "ZONE: one lowercase word naming a shelf for these things (like: elements)\n"
            "If the questions don't make sense, reply UNKNOWN.")


def parse_meta(reply):
    """Gemma's 4 lines -> {"things", "means", "example", "zone"}, or None when it said UNKNOWN or left a line out."""
    if not reply or "unknown" in reply.lower().split("\n")[0]:
        return None
    got = {}
    for line in reply.splitlines():
        m = re.match(r"^\s*\**\s*(THINGS|MEANS|EXAMPLE|ZONE)\s*\**\s*:\s*(.+)$", line.strip(), re.I)
        if m:
            got[m.group(1).lower()] = m.group(2).strip().strip("*").strip(" .\"'")
    if not got.get("things") or not got.get("means"):
        return None
    ex = [w.strip().lower() for w in re.split(r"[,/;]| and ", got.get("example", ""))]
    ex = [w for w in ex if WORD.match(w)][:2]
    zone = re.sub(r"[^a-z]", "", got.get("zone", "").lower().split()[-1]) if got.get("zone") else ""
    return {"things": got["things"][:80].lower(), "means": got["means"][:80].lower(),
            "example": ", ".join(ex), "zone": zone if WORD.match(zone or "") else FILL_ZONE}


def question(shape):
    """'what is the origin of {t}' -> 'What is the origin of {t}?'"""
    q = shape.strip().rstrip("?").strip()
    return q[:1].upper() + q[1:] + "?"


def asks(kind, shapes, means):
    """Three ways to ask: tiny's own wordings first, padded from the meaning."""
    out = []
    for s in shapes:
        q = question(s)
        if q not in out:
            out.append(q)
        if len(out) == 3:
            return out
    for q in (f"What is the {means} of {{t}}?", f"{{T}}: {kind} ({means})?", f"Name the {kind} of {{t}}."):
        if q not in out and len(out) < 3:
            out.append(q)
    return out


def make_topic(kind, shapes, meta):
    pid = KIND_PROPS.get(kind)
    return Topic(f"fill-{kind}", meta["zone"], meta["things"], kind, meta["means"], asks(kind, shapes, meta["means"]),
                 type="text", hint=f"a short answer, 1 to 4 words ({meta['means']})", tol=0,
                 check=(WD, None, pid, "item", False) if pid else None, example=meta["example"] or "the first, the second",
                 cue=[kind] + [w for w in re.findall(r"[a-z]+", meta["means"]) if len(w) > 3][:3], soft=True)


def fill_topics(model, wanted, log=print):
    """One Gemma call for all wanted kinds -> a topic per kind Gemma could make sense of."""
    kinds = sorted(wanted)
    if not kinds:
        return []
    replies = model.ask([meta_prompt(k, wanted[k]) for k in kinds], max_new=120)
    out = []
    for k, r in zip(kinds, replies):
        meta = parse_meta(r)
        if meta is None:
            log(f"fill {k}: Gemma couldn't tell what it asks about, skipped ({r.strip()[:60]!r})")
            continue
        t = make_topic(k, wanted[k], meta)
        log(f"fill {k}: {meta['things']} · {meta['means']} · zone {t.zone}" + (f" · checked with Wikidata {t.check[2]}" if t.check else ""))
        out.append(t)
    return out
