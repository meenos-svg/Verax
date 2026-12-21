"""Offline tests for the leech: a pretend Gemma and a pretend source, so no GPU or network is needed.
    python -m pytest leech/test_leech.py   (or just: python leech/test_leech.py)
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(__file__))
import leech  # noqa: E402
from topics import BY_ID, TOPICS  # noqa: E402
from units import read  # noqa: E402


class FakeGemma:
    """Answers from a table: lists for list prompts, a value per (thing, wording) for fact prompts."""
    def __init__(self, lists, facts, wordings):
        self.lists, self.facts, self.wordings = lists, facts, wordings

    def ask(self, prompts, max_new=32):
        out = []
        for p in prompts:
            if p.startswith("List") or p.startswith("Name"):
                out.append(self.lists[0] if p.startswith("List") else self.lists[1])
            elif p.startswith("Write"):
                out.append(self.wordings)
            else:
                q = p.split("\n")[0]
                hit = next((v for k, v in self.facts.items() if k in q.lower()), "UNKNOWN")
                if isinstance(hit, list):   # a different answer per wording
                    topic = BY_ID["elements-density"]
                    i = next(j for j, a in enumerate(topic.ask) if a.split("{t}")[0].lower() in q.lower())
                    hit = hit[i]
                out.append(hit)
        return out


def fake_lookup(topic, things):
    table = {"iron": 7.874, "gold": 19.3, "osmium": 22.59}
    return {t: {"source": "wikidata Q1 P2054", "values": [(table[t], "g/cm3")], "best": (table[t], "g/cm3")} for t in things if t in table}


def test_units():
    assert read("7.87 g/cm³") == (7.87, "g/cm3")
    assert read("about 1,538 °C (2,800 °F)") == (1538.0, "c")
    assert read("R-3.7 per inch")[0] == 3.7
    assert read("UNKNOWN") is None


def test_agree_and_text():
    t = BY_ID["countries-currency"]
    assert leech.agree(t, ["yen", "japanese yen", "yen"]) == ("agree", "yen")
    assert leech.agree(t, ["yen", None, "yen"])[0] == "unknown"
    assert leech.clean_text("The **Euro** (EUR).") == "euro"
    d = BY_ID["elements-density"]
    assert leech.agree(d, [(7.87, "g/cm3"), (7.874, "g/cm3"), (7.86, "g/cm3")])[0] == "agree"
    assert leech.agree(d, [(7.87, "g/cm3"), (8.9, "g/cm3"), (7.86, "g/cm3")])[0] == "disagree"
    s = BY_ID["elements-symbol"]
    assert leech.agree(s, ["Fe", "Fe", "fe"])[0] == "disagree"   # symbols keep capitals
    assert leech.clean_text("H₂O", cased=True) == "H2O"


def test_wordings():
    w = leech.parse_wordings("1. How dense is THING?\n2. what's the density of thing\n3. THING density 12\n4. density\n5. how dense are things")
    assert w == ["how dense is {t}", "what's the density of {t}", "how dense are {t}s"]
    t = BY_ID["woods-janka"]
    w = leech.parse_wordings("is this THING harder than a nail\nhow hard is [THING]\nwhat is the janka rating of THING\nhow big is THING\n"
                             "can you tell me the janka hardness of THING", topic=t)
    assert w == ["how hard is {t}", "what is the janka rating of {t}", "can you tell me the janka hardness of {t}"]


def test_tidy():
    d = BY_ID["elements-melting"]
    assert leech.tidy("1766.3\nthought\n1766.3") == "1766.3"
    assert leech.tidy(".\nthought\n1455") == "1455"
    assert leech.tidy("a number in degrees Celsius: 1473", d) == "1473"
    assert leech.tidy("1 inch = 2.54 cm") == "2.54 cm"
    c = BY_ID["animals-class"]
    assert leech.agree(c, [leech.answer(c, x) for x in ["Mammal", "Mammalia", "mammal."]]) == ("agree", "mammal")
    assert leech.things_from(["a\nbbb\nccc\nddd", "ddd\neee"]) == ["ddd", "bbb", "ccc", "eee"]


def test_run():
    topic = BY_ID["elements-density"]
    gem = FakeGemma(
        ["iron\ngold\nosmium\nunobtainium\nlead\nneon", "1. Iron\n2. Gold\n- osmium\nlead\nneon\ncopper"],
        {"of the chemical element iron": "7.874 g/cm³", "is iron": "7.87", "pure iron": "7.87 g/cm3",
         "gold": "19.3 g/cm3",
         "osmium": "21.0 g/cm3",                                         # wrong, the same 3 ways -> clash
         "lead": ["11.34 g/cm3", "13.6 g/cm3", "11.3 g/cm3"],            # a bluff
         "neon": "UNKNOWN"},
        "how dense is THING\nTHING density\nwhat is the density of THING")
    shelf = ({("gold", "density"): ["19.3 g/cm3"]}, set())
    res = leech.run(gem, [topic], n_things=10, shelf=shelf, log=lambda *_: None, lookup=fake_lookup)
    cards = {c["thing"]: c for c in res["cards"]}
    assert set(cards) == {"iron"} and cards["iron"]["checked"] and cards["iron"]["value"] == "7.87 g/cm3"
    deb = {d["thing"]: d for d in res["debunked"]}
    assert deb["osmium"]["how"] == "clash" and deb["osmium"]["right"] == "22.59 g/cm3"
    assert deb["lead"]["how"] == "bluff"
    assert "neon" not in deb and "unobtainium" not in cards       # unknown is quiet; not on both lists
    assert res["report"][0]["known wrong"] == 1                     # gold was on the shelf
    assert res["kinds"]["density"][0] == "how dense is {t}"
    json.dumps(res)


def test_random_runs():
    """A seeded run skips known facts, mixes in Wikidata's pool, and two seeds give different orders."""
    topic = BY_ID["elements-density"]
    seen = []

    class Gem(FakeGemma):
        def ask(self, prompts, max_new=32):
            seen.extend(p for p in prompts if p.startswith(("List", "Name")))
            return super().ask(prompts, max_new)

    gem = Gem(["iron\ngold\nosmium", "lead\nneon\niron"], {"iron": "7.87 g/cm3", "gold": "19.3 g/cm3", "osmium": "22.59 g/cm3",
              "copper": "8.96 g/cm3", "zinc": "7.14 g/cm3"}, "how dense is THING")
    wiki = lambda t, n, seed: ["copper", "zinc", "iron"]
    known = {("iron", "density"), ("gold", "symbol")}
    res = leech.run(gem, [topic], n_things=10, log=lambda *_: None, lookup=fake_lookup, seed=5, known=known, pool=wiki)
    asked = [a.split("|")[0] for a in res["asked"]]
    assert "iron" not in asked and "gold" in asked and {"copper", "zinc"} <= set(asked)   # gold|symbol is another kind
    assert res["report"][0]["skipped"] == 1 and res["report"][0]["from wikidata"] == 2 and res["seed"] == 5
    assert "Leave out these" in seen[0] and "iron" in seen[0] and "start with one of these letters" in seen[1]
    orders = {tuple(leech.run(gem, [topic], 10, log=lambda *_: None, lookup=fake_lookup, seed=s, pool=wiki)["asked"]) for s in range(6)}
    assert len(orders) > 1
    done = leech.done_list(res, known)
    assert "iron|density" in done and "copper|density" in done
    # everything asked is known next time, so a second run over the same pool has nothing new
    again = leech.run(gem, [topic], 10, log=lambda *_: None, lookup=fake_lookup, seed=6, pool=wiki,
                      known=leech.load_known([_write(done, ".txt")]))
    assert again["asked"] == [] and again["cards"] == []


def _write(text, ext):
    f = tempfile.NamedTemporaryFile("w", suffix=ext, delete=False)
    f.write(text); f.close()
    return f.name


def test_known_files():
    phone = _write(json.dumps({"format": "verax-debunked/1", "debunked": [{"thing": "lead", "kind": "density", "wrong": "13", "skip": True}],
                               "known": ["Iron|density", "tokyo|country"]}), ".json")
    old = _write(json.dumps({"cards": [{"thing": "gold", "kind": "density"}], "debunked": []}), ".json")
    k = leech.load_known([phone, old])
    assert k == {("iron", "density"), ("tokyo", "country"), ("lead", "density"), ("gold", "density")}
    d = tempfile.mkdtemp()
    os.makedirs(d + "/run-3")
    for name in ["verax-debunked.json", "run-3/leech.json", "run-3/leech-done.txt", "run-3/leech-report.txt"]:
        open(os.path.join(d, name), "w").write("{}")
    shelves, known = leech.find_inputs(d)
    assert [os.path.basename(p) for p in shelves] == ["verax-debunked.json"]
    assert sorted(os.path.basename(p) for p in known) == ["leech-done.txt", "leech.json", "verax-debunked.json"]


def test_topics():
    ids = [t.id for t in TOPICS]
    assert len(ids) == len(set(ids))
    for t in TOPICS:
        assert len(t.ask) == 3 and all("{t}" in a or "{T}" in a for a in t.ask), t.id
        assert t.kind.isalpha() and t.kind.islower(), t.id


class FillGemma:
    """Answers the fill steps: the meta question, the lists, and a value per (thing, wording)."""
    def __init__(self, facts):
        self.facts = facts

    def ask(self, prompts, max_new=32):
        out = []
        for p in prompts:
            if p.startswith("A quiz app"):
                out.append("UNKNOWN" if '"wibble"' in p else
                           "THINGS: foods and drinks\nMEANS: country it comes from\nEXAMPLE: sushi, pizza\nZONE: Foods")
            elif p.startswith("List") or p.startswith("Name"):
                out.append("sushi\npizza\ntea")
            else:
                q = p.split("\n")[0].lower()
                thing = next(t for t in self.facts if t in q)
                v = self.facts[thing]
                out.append(v[[i for i, w in enumerate(("what is the origin", "where does", "what is the country")) if w in q][0]]
                           if isinstance(v, list) else v)
        return out


def test_fill():
    import fill
    d = tempfile.mkdtemp()
    p = os.path.join(d, "verax-debunked.json")
    json.dump({"format": "verax-debunked/1", "debunked": [], "known": [],
               "wanted": [{"kind": "origin", "shapes": ["what is the origin of {t}", "where does {t} come from", "bad shape"]},
                          {"kind": "wibble", "shapes": ["wibble {t}"]}, {"kind": "Bad Kind", "shapes": []}]}, open(p, "w"))
    wanted = fill.load_wanted([p, os.path.join(d, "missing.txt")])
    assert wanted == {"origin": ["what is the origin of {t}", "where does {t} come from"], "wibble": ["wibble {t}"]}
    assert fill.parse_meta("UNKNOWN") is None
    m = fill.parse_meta("**THINGS:** foods\nMEANS: country it comes from.\nEXAMPLE: Sushi, pizza\nZONE: the foods")
    assert m == {"things": "foods", "means": "country it comes from", "example": "sushi, pizza", "zone": "foods"}
    g = FillGemma({"sushi": "Japan", "pizza": ["Italy", "Italy", "Italy"], "tea": ["China", "India", "China"]})
    logs = []
    ts = fill.fill_topics(g, wanted, log=logs.append)
    assert [t.id for t in ts] == ["fill-origin"] and any("wibble" in l and "skipped" in l for l in logs)
    t = ts[0]
    assert t.soft and t.zone == "foods" and t.check[2] == "P495" and t.ask[:2] == ["What is the origin of {t}?", "Where does {t} come from?"]
    t.ask[2] = "What is the country of origin of {t}?"
    src = {"pizza": {"source": "wikidata Q1 P495", "values": [("Italy", [])], "best": ("Italy", [])},
           "sushi": {"source": "wikidata Q2 P495", "values": [("China", [])], "best": ("China", [])}}
    res = leech.run(g, ts, 3, minutes=10, log=lambda s: None,
                    lookup=lambda topic, things: {k: v for k, v in src.items() if k in things} if topic.soft else {})
    by = {c["thing"]: c for c in res["cards"]}
    assert by["pizza"]["checked"] and by["pizza"]["fill"] and by["pizza"]["value"] == "italy"
    assert not by["sushi"]["checked"] and "china" in by["sushi"]["note"]      # a mismatch is a note, not a clash
    assert [d_["thing"] for d_ in res["debunked"]] == ["tea"] and res["debunked"][0]["how"] == "bluff"
    assert "origin" not in res["kinds"]
    assert res["report"][0]["topic"] == "fill-origin"


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("ok", name)
