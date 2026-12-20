"""
Cross-checks for the leech: what a trusted source says about a thing, so Gemma's answer can be matched against it.

Wikidata (CC0) through its public SPARQL service, and PubChem (NIH, public domain data) through its REST service.
A source that can't be reached or doesn't know the thing gives nothing back, and the card just stays "not
cross-checked". It never counts as a disagreement.
"""
import json
import re
import time
import urllib.parse
import urllib.request

from units import read, convert

WDQS = "https://query.wikidata.org/sparql"
PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{}/property/MolecularFormula,MolecularWeight/JSON"
AGENT = "VeraxLeech/1.0 (https://github.com/meenos-svg/verax)"

# Wikidata's unit labels -> the leech's short units
WD_UNITS = {
    "gram per cubic centimetre": "g/cm3", "kilogram per cubic metre": "kg/m3", "gram per litre": "g/l", "kilogram per litre": "kg/l",
    "gram per millilitre": "g/ml", "degree Celsius": "c", "kelvin": "k", "degree Fahrenheit": "f", "kilometre": "km", "metre": "m",
    "mile": "mi", "foot": "ft", "centimetre": "cm", "millimetre": "mm", "day": "days", "year": "years", "annum": "years", "hour": "hours",
    "square kilometre": "km2", "square metre": "m2", "cubic metre": "m3", "kilogram": "kg", "gram": "g", "litre": "l",
    "dalton": "u", "atomic mass unit": "u", "gram per mole": "g/mol", "1": "",
}


def _get(url, data=None, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001 - any failure means "no source"
            err = e
            if getattr(e, "code", 0) == 404:
                return None
            time.sleep(2 + 4 * i)
    print(f"  source not reached: {url[:80]}… ({err})", flush=True)
    return None


def _names(thing, prefixes):
    """'everest' -> {'everest', 'Everest', 'Mount Everest'}: the spellings a source may use."""
    t = thing.lower()
    out = {t: thing, t.capitalize(): thing, t.title(): thing}
    for p in prefixes:
        out[p.replace("{T}", t.capitalize()).replace("{t}", t)] = thing
    return out


def _sparql(check, names):
    cls, pid, typ, sub = check[1], check[2], check[3], check[4]
    values = " ".join(json.dumps(n) + "@en" for n in names)
    if cls is None:
        klass = ""
    elif sub:
        klass = f"?item wdt:P31/wdt:P279* wd:{cls} ."
    else:
        klass = f"?item wdt:P31 wd:{cls} ."
    if typ == "quantity":
        val = (f"?st psv:{pid} ?n . ?n wikibase:quantityAmount ?v ; wikibase:quantityUnit ?u . "
               "OPTIONAL { ?u rdfs:label ?unit . FILTER(LANG(?unit) = \"en\") }")
        extra = "?unit"
    elif typ == "item":
        val = (f"?st ps:{pid} ?val . ?val rdfs:label ?v . FILTER(LANG(?v) = \"en\") "
               "OPTIONAL { ?val skos:altLabel ?alt . FILTER(LANG(?alt) = \"en\") }")
        extra = ""
    elif typ == "year":
        val = f"?st ps:{pid} ?d . BIND(YEAR(?d) AS ?v)"
        extra = ""
    else:
        val = f"?st ps:{pid} ?v ."
        extra = ""
    alts = '(GROUP_CONCAT(DISTINCT ?alt; separator="|") AS ?alts)' if typ == "item" else ""
    return (f"SELECT ?name ?item ?sl ?v {extra} ?rank {alts} WHERE {{ VALUES ?name {{ {values} }} "
            f"?item rdfs:label|skos:altLabel ?name . {klass} ?item wikibase:sitelinks ?sl . "
            f"?item p:{pid} ?st . ?st wikibase:rank ?rank . FILTER(?rank != wikibase:DeprecatedRank) {val} }} "
            f"GROUP BY ?name ?item ?sl ?v {extra} ?rank")


def wikidata(topic, things, chunk=40):
    """
    {thing: {"source": "wikidata Q.. P..", "values": [...], "best": value}} for the things Wikidata has. A value is
    (number, short unit) for quantities and years, or (label, [aliases]) for items and strings. The item with the most
    Wikipedia articles wins when a name fits several.
    """
    check = topic.check
    out = {}
    things = list(things)
    for i in range(0, len(things), chunk):
        names = {}
        for t in things[i:i + chunk]:
            names.update(_names(t, topic.prefixes))
        q = _sparql(check, names)
        res = _get(WDQS, data=urllib.parse.urlencode({"query": q, "format": "json"}).encode())
        if not res:
            continue
        per = {}
        for b in res["results"]["bindings"]:
            def g(k):
                return b.get(k, {}).get("value")
            thing = names.get(g("name"))
            if thing is None:
                continue
            qid = g("item").rsplit("/", 1)[-1]
            sl = int(g("sl") or 0)
            pref = (g("rank") or "").endswith("PreferredRank")
            v = g("v")
            if v is None:
                continue
            if check[3] == "quantity":
                try:
                    x = float(v)
                except ValueError:
                    continue
                unit = WD_UNITS.get(g("unit") or "1", None)
                if unit is None:
                    parsed = read("1 " + (g("unit") or ""))
                    unit = parsed[1] if parsed else None
                if unit is None:
                    continue
                c = convert(topic.kind, x, unit)
                if c is None:
                    continue
                val = c
            elif check[3] == "year":
                try:
                    val = (float(v), "")
                except ValueError:
                    continue
            else:
                alts = [a for a in (g("alts") or "").split("|") if a]
                val = (v, alts)
            per.setdefault(thing, {}).setdefault(qid, {"sl": sl, "values": [], "pref": []})
            e = per[thing][qid]
            if val not in e["values"]:
                e["values"].append(val)
            if pref and val not in e["pref"]:
                e["pref"].append(val)
        for thing, items in per.items():
            qid, e = max(items.items(), key=lambda kv: kv[1]["sl"])
            out[thing] = {"source": f"wikidata {qid} {check[2]}", "values": e["values"],
                          "best": (e["pref"] or e["values"])[0]}
        time.sleep(1)
    return out


def pubchem(topic, things):
    """{thing: {...}} from PubChem's first match for the name: formula (text) or molecular weight (g/mol)."""
    prop = topic.check[1]
    out = {}
    for t in things:
        res = _get(PUBCHEM.format(urllib.parse.quote(t)), tries=2)
        try:
            p = res["PropertyTable"]["Properties"][0]
        except (TypeError, KeyError, IndexError):
            continue
        if prop == "MolecularWeight":
            try:
                val = (float(p["MolecularWeight"]), "g/mol")
            except (KeyError, ValueError):
                continue
        else:
            if "MolecularFormula" not in p:
                continue
            val = (p["MolecularFormula"], [])
        out[t] = {"source": f"pubchem CID {p.get('CID', '')}".strip(), "values": [val], "best": val}
        time.sleep(0.25)   # PubChem asks for at most 5 requests a second
    return out


def pool(topic, n=60, seed=0, fame=40):
    """
    Random things of the topic's kind from Wikidata, so each run can reach past the things Gemma lists first: n
    one-word names (lowercase) of items in the topic's class that have the value the topic asks for and at least
    [fame] Wikipedia articles (so they are well-known enough for Gemma to know). The order comes from [seed], so a
    run can be repeated. Topics with no Wikidata class give nothing, and a failed query gives nothing.
    """
    if not topic.check or topic.check[0] != "wikidata" or topic.check[1] is None or n <= 0:
        return []
    cls, pid, sub = topic.check[1], topic.check[2], topic.check[4]
    klass = f"?item wdt:P31/wdt:P279* wd:{cls} ." if sub else f"?item wdt:P31 wd:{cls} ."
    q = (f"SELECT DISTINCT ?item ?label WHERE {{ ?item wdt:{pid} ?x ; wikibase:sitelinks ?sl . FILTER(?sl >= {int(fame)}) "
         f"{klass} ?item rdfs:label ?label . FILTER(LANG(?label) = \"en\") "
         f"FILTER(REGEX(?label, \"^[A-Za-z]+( [A-Za-z]+){{0,2}}$\")) }} "
         f"ORDER BY MD5(CONCAT(STR(?item), \"{int(seed)}\")) LIMIT {int(n) * 3}")
    res = _get(WDQS, data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(), tries=2)
    if not res:
        return []
    # "Mount Everest" -> "everest" for topics whose sources add a word to the name
    pats = [p.replace("{T}", "(?P<w>[A-Za-z]+)").replace("{t}", "(?P<w>[A-Za-z]+)") for p in topic.prefixes]
    out = []
    for b in res["results"]["bindings"]:
        label = b["label"]["value"]
        w = label if " " not in label else next((m.group("w") for m in (re.fullmatch(p, label) for p in pats) if m), None)
        if w and 3 <= len(w) <= 20 and w.lower() not in out:
            out.append(w.lower())
    return out[:n]


def lookup(topic, things):
    if not topic.check or not things:
        return {}
    if topic.check[0] == "wikidata":
        return wikidata(topic, things)
    if topic.check[0] == "pubchem":
        return pubchem(topic, things)
    return {}
