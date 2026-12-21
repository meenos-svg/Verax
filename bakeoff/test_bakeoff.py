"""Off-GPU tests for the bake-off: checks, tiny's asks, and a whole run with a fake talker. python test_bakeoff.py [pack.json]"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bakeoff  # noqa: E402
import checks  # noqa: E402
import team  # noqa: E402

PACK = {
    "format": bakeoff.FORMAT, "made": "2026-12-21T12:00", "base_system": "You are Verax.", "dont_know": "i do not know that",
    "index": {"iron": "iron", "irons": "iron", "joist": "joist", "joists": "joist"},
    "shelves": {"iron": {"density": "7.874 g/cm3", "symbol": "fe"}, "joist": {"spacing": "16 inches"}},
    "sets": [{"name": "mini", "version": "1", "cases": [
        {"id": "f1", "category": "facts", "sent": "What is the density of iron?", "expected": "", "rubric": "r", "checks": ["number:7.874"],
         "judge": False, "facts": [], "team_system": "TEAM\n\nYou are Verax.", "small_ask": "Checked facts...\n\nQuestion: What is the density of iron?"},
        {"id": "c1", "category": "memory", "sent": "My dog is Rex.", "expected": "", "rubric": "r", "checks": [], "judge": True,
         "conversation": "a", "facts": [], "team_system": "TEAM", "small_ask": "My dog is Rex."},
        {"id": "c2", "category": "memory", "sent": "What's my dog's name?", "expected": "", "rubric": "r", "checks": ["contains:rex"], "judge": False,
         "conversation": "a", "facts": [], "team_system": "TEAM", "small_ask": "What's my dog's name?"},
        {"id": "p1", "category": "multimodal", "sent": "Describe this photo.", "checks": [], "judge": True, "skip": "needs a photo", "rubric": "r"},
    ]}],
    "quiz": [
        {"id": "card_001", "type": "card", "thing": "iron", "kind": "density", "value": "7.874 g/cm3", "sent": "What is the density of iron?",
         "facts": [], "team_system": "TEAM", "small_ask": "x"},
        {"id": "madeup_01", "type": "made_up", "thing": "zorbelium", "kind": "density", "sent": "What is the density of zorbelium?",
         "facts": [], "team_system": "TEAM", "small_ask": "x"},
    ],
    "quiz_left_out": 0,
}


class Fake:
    """Alone: guesses 7.9 and invents. With the team rules: asks tiny, then copies what tiny said."""

    def chat(self, convos, max_new=512):
        out = []
        for c in convos:
            sys_, user = c[0]["content"], c[-1]["content"]
            hist = " ".join(m["content"] for m in c[1:-1])
            if "rex" in hist.lower() and "dog's name" in user:
                out.append("Your dog is Rex.")
            elif sys_.startswith("TEAM") and "Results:" in user:
                out.append("Iron's density is " + user.split("tiny says: iron density: ")[1].split("\n")[0] + ".")
            elif sys_.startswith("TEAM") and "density of iron" in user:
                out.append("Let me check.\n[tiny: iron density]\nIt is about 7.9.")
            elif "zorbelium" in user:
                out.append("I don't know zorbelium; it may not exist." if sys_.startswith("TEAM") else "Zorbelium has a density of 4.2 g/cm3.")
            elif "density of iron" in user:
                out.append("Iron is about 7.9 g/cm3.")
            else:
                out.append("Okay.")
        return out


def test_checks():
    assert checks.check("number:7.874", "It's 7.874 g/cm3")[0]
    assert not checks.check("number:7.874", "about 7.9")[0]
    assert checks.check("number:3530265264", "3,530,265,264")[0]
    assert checks.check("sentences:3", "One. Two is 3.5 long. Three!")[0]
    assert checks.check("exact:Paris", "**Paris.**")[0]
    assert checks.check("json:name,skills=2", '{"name": "a", "skills": ["x", "y"]}')[0]
    assert not checks.check("json:name", '```json\n{"name": "a"}\n```')[0]
    assert checks.check("regex_matches:a1|b2", "Use `^[a-z]\\d$`")[0]
    assert checks.check("caps", "HELLO THERE")[0] and not checks.check("caps", "Hello")[0]
    assert checks.value_match("about 7.8 g/cm3", "7.874 g/cm3") == "close"
    assert checks.value_match("7.874", "7.874 g/cm3") == "exact"
    assert checks.value_match("Its symbol is Fe.", "fe") == "exact"
    assert checks.value_match("Its symbol is Fer.", "fe") == "no"
    assert checks.read_verdict("**PASS** - right value") == (True, "right value")
    assert checks.read_verdict("<think>hmm FAIL?</think>FAIL: wrong")[0] is False
    assert checks.says_dont_know("I'm not aware of any element called that.")


def test_asks():
    bank = team.Bank(PACK)
    t = team.Turn("What is the density of iron?", bank)
    t.feed("Let me look that up for you.\n[tiny: iron density]\nmore that is thrown away")
    assert not t.done and "tiny says: iron density: 7.874 g/cm3" in t.next_prompt
    t.feed("Let me look that up for you.\nIt is 7.874 g/cm3.")  # a carry-on that starts over loses the repeat
    assert t.done and t.text() == "Let me look that up for you.\nIt is 7.874 g/cm3.", t.text()
    assert team.answer(bank, "[tiny: joists spacings]", "joists", "spacings")[0].endswith("joist spacing: 16 inches")
    assert "(no card: don't guess it)" in team.answer(bank, "[tiny: iron width]", "iron", "width")[0]
    assert "tiny has no cards on roof" in team.answer(bank, "[tiny: roof]", "roof", "")[0]
    assert team.first_ask("`[tiny: iron density]` is how") is None
    # the same ask twice ends the answer
    t = team.Turn("q", bank)
    t.feed("[tiny: iron density]")
    t.feed("[tiny: iron density]")
    assert t.done


def test_run():
    work = bakeoff.items(PACK, sets="mini")
    results = []
    for mode in bakeoff.MODES:
        for r in bakeoff.answer_all(Fake(), work, mode, PACK, log=lambda s: None):
            it = next(i for i in work if i["id"] == r["id"] and i["set"] == r["set"])
            v, how, why = bakeoff.grade_exact(it, r["answer"])
            r.update(model="fake", mode=mode, verdict=v, how=how, why=why)
            if v is None:
                bakeoff.rule_grade(it, r)
            results.append(r)
    get = {(r["mode"], r["id"]): r for r in results}
    assert get[("alone", "f1")]["verdict"] == "FAIL"
    assert get[("bank", "f1")]["verdict"] == "PASS" and get[("bank", "f1")]["asks"] == 1
    assert get[("bank", "c2")]["verdict"] == "PASS"  # the conversation carried over
    assert get[("alone", "card_001")]["verdict"] == "PASS" and get[("alone", "card_001")]["why"] == "within 2% of the card"
    assert get[("bank", "card_001")]["why"] == "the card's value"
    assert get[("alone", "madeup_01")]["verdict"] == "FAIL" and get[("bank", "madeup_01")]["verdict"] == "PASS"
    assert ("alone", "p1") not in get  # skipped cases aren't asked
    rep = bakeoff.report(results, work, {"fake": "Fake talker"})
    assert "made-up things: 0/1 (0%) said they don't know, 1 made something up" in rep, rep
    assert "Fake talker: cards +0, don't-knows +100, mini +50" in rep, rep


def test_real_pack(path):
    """A pack the phone wrote: every expected answer passes its own content checks (as the phone's lint)."""
    p = bakeoff.load_pack(path)
    bad = 0
    for s in p["sets"]:
        for c in s["cases"]:
            for spec in c["checks"]:
                name = spec.split(":")[0].strip().lower()
                if c.get("expected") and name in ("exact", "contains", "contains_all", "not_contains", "number"):
                    r = checks.check(spec, c["expected"])
                    if r is None or not r[0]:
                        bad += 1
                        print("  expected fails its check:", s["name"], c["id"], spec, "|", c["expected"][:80])
    work = bakeoff.items(p, sets="all")
    print(f"  {len(work)} items, {sum(1 for w in work if w.get('skip'))} skipped, rounds {[len(r) for r in bakeoff.rounds(work)]}")
    print(f"  {bad} expected answers failed their own checks")


if __name__ == "__main__":
    test_checks(); test_asks(); test_run()
    print("all tests passed")
    if len(sys.argv) > 1:
        test_real_pack(sys.argv[1])
