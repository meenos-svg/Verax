"""
What the leech quizzes Gemma on, topic by topic. Broad on purpose: science, the world, building, everyday things.

Each topic is one kind of card about one kind of thing. Gemma lists the things itself (asked two different ways; only
things on both lists are kept), then each thing is asked three ways. The three questions below are prompts for Gemma,
never training text for Verax: Verax only ever gets the values (checked) and Gemma's own practice wordings.

`check` says which source can cross-check the value:
  ("wikidata", class QID, property, type, subclasses)   type: "quantity", "item" or "string"
  ("pubchem", "MolecularFormula" or "MolecularWeight")
  None: no source; agreed cards still come in, but with a red note so they're checked one by one.
`tol` is how close two numbers must be to count as the same (a share of the bigger one); 0 means exact.
"""
from dataclasses import dataclass, field


@dataclass
class Topic:
    id: str
    zone: str           # the bank zone new things are filed in
    things: str         # what the things are, plural ("chemical elements")
    kind: str           # the card kind (one word)
    what: str           # what the kind means, for Gemma ("density at room temperature")
    ask: list           # three ways to ask, {t} is the thing
    type: str = "number"   # "number" or "text"
    hint: str = ""      # what the answer should look like ("a number in g/cm3")
    tol: float = 0.03
    check: tuple = None
    example: str = ""   # two example things, to show Gemma the one-word style
    prefixes: list = field(default_factory=list)   # other ways a source names the thing ("Mount {T}")
    cased: bool = False  # keep capitals in the value (formulas, symbols)
    aliases: dict = field(default_factory=dict)   # other spellings of the same answer ("mammalia" -> "mammal")
    cue: list = field(default_factory=list)       # words a practice question may use for this kind ("hard", "dense")
    soft: bool = False   # a fill topic (fill.py): a source mismatch is a red note on the card, never a clash


WD = "wikidata"

TOPICS = [
    # --- science ---------------------------------------------------------------------------------------------
    Topic("elements-density", "elements", "chemical elements", "density", "density at room temperature",
          ["What is the density of the chemical element {t}?", "How dense is {t} (the element), in g/cm3?",
           "Give the density of pure {t} at room temperature."],
          hint="a number in g/cm3 (a gas at room temperature is far below 1, like 0.0018)", check=(WD, "Q11344", "P2054", "quantity", False),
          example="iron, neon", cue=["dense", "heavy"]),
    Topic("elements-melting", "elements", "chemical elements", "melting", "melting point",
          ["What is the melting point of the element {t}?", "At what temperature does pure {t} melt?",
           "Melting point of {t} (chemical element), in degrees Celsius?"],
          hint="a number in degrees Celsius", tol=0.02, check=(WD, "Q11344", "P2101", "quantity", False), example="iron, neon"),
    Topic("elements-boiling", "elements", "chemical elements", "boiling", "boiling point",
          ["What is the boiling point of the element {t}?", "At what temperature does pure {t} boil?",
           "Boiling point of {t} (chemical element), in degrees Celsius?"],
          hint="a number in degrees Celsius", tol=0.02, check=(WD, "Q11344", "P2102", "quantity", False), example="iron, neon"),
    Topic("elements-symbol", "elements", "chemical elements", "symbol", "chemical symbol",
          ["What is the chemical symbol for {t}?", "Which symbol stands for the element {t} on the periodic table?",
           "{T} is written as what symbol in chemistry?"],
          type="text", hint="the symbol only", check=(WD, "Q11344", "P246", "string", False), example="iron, neon", cased=True),
    Topic("elements-atomic", "elements", "chemical elements", "atomic", "atomic number",
          ["What is the atomic number of {t}?", "How many protons does an atom of {t} have?",
           "Which number is the element {t} on the periodic table?"],
          hint="a whole number", tol=0, check=(WD, "Q11344", "P1086", "quantity", False), example="iron, neon"),
    Topic("compounds-formula", "compounds", "common chemical compounds with one-word names", "formula", "chemical formula",
          ["What is the chemical formula of {t}?", "Write the molecular formula for {t}.", "{T}: which formula?"],
          type="text", hint="the formula only, like H2O", check=("pubchem", "MolecularFormula"), example="ammonia, methane", cased=True),
    Topic("compounds-molar", "compounds", "common chemical compounds with one-word names", "molar", "molar mass",
          ["What is the molar mass of {t}?", "How many grams does one mole of {t} weigh?", "Molecular weight of {t} in g/mol?"],
          hint="a number in g/mol", tol=0.01, check=("pubchem", "MolecularWeight"), example="ammonia, methane"),
    Topic("minerals-hardness", "minerals", "minerals and gemstones", "hardness", "hardness on the Mohs scale",
          ["What is the Mohs hardness of {t}?", "How hard is the mineral {t} on the Mohs scale?",
           "{T}: hardness (Mohs)?"],
          hint="a number on the Mohs scale", tol=0.1, cue=["hard"], check=(WD, "Q12089225", "P1088", "quantity", False), example="quartz, talc"),
    Topic("planets-radius", "planets", "planets of our solar system", "radius", "mean radius",
          ["What is the mean radius of the planet {t}?", "How big is {t} (the planet): its radius in km?",
           "Radius of planet {t}?"],
          hint="a number in km", check=(WD, "Q634", "P2120", "quantity", True), example="mars, venus"),
    Topic("planets-orbit", "planets", "planets of our solar system", "orbit", "time to orbit the Sun once",
          ["How long does the planet {t} take to orbit the Sun once?", "How long is a year on {t}, in Earth days?",
           "Orbital period of the planet {t}?"],
          hint="a number in Earth days", check=(WD, "Q634", "P2146", "quantity", True), example="mars, venus"),
    Topic("animals-lifespan", "animals", "common animals", "lifespan", "typical lifespan in the wild",
          ["How long does a {t} usually live in the wild?", "What is the typical lifespan of a {t}?",
           "A wild {t} lives about how many years?"],
          hint="one number of years", tol=0.15, example="lion, horse"),
    Topic("animals-class", "animals", "common animals", "class", "animal class (mammal, bird, reptile, amphibian, fish or insect)",
          ["Is a {t} a mammal, bird, reptile, amphibian, fish or insect?",
           "Which group is the {t} in: mammal, bird, reptile, amphibian, fish or insect?",
           "{T}: mammal, bird, reptile, amphibian, fish or insect?"],
          type="text", hint="one word: mammal, bird, reptile, amphibian, fish or insect", example="lion, eagle",
          aliases={"mammalia": "mammal", "mammals": "mammal", "aves": "bird", "birds": "bird", "reptilia": "reptile",
                   "reptiles": "reptile", "amphibia": "amphibian", "amphibians": "amphibian", "insecta": "insect",
                   "insects": "insect", "actinopterygii": "fish", "pisces": "fish", "fishes": "fish"},
          cue=["kind", "type", "group", "animal", "mammal", "bird"]),
    # --- the world -------------------------------------------------------------------------------------------
    Topic("countries-capital", "countries", "countries with one-word names", "capital", "capital city",
          ["What is the capital of {t}?", "Which city is the capital of the country {t}?", "{T}'s capital city is?"],
          type="text", hint="the city name only", check=(WD, "Q3624078", "P36", "item", False), example="france, japan"),
    Topic("countries-continent", "countries", "countries with one-word names", "continent", "continent",
          ["Which continent is {t} on?", "On what continent is the country {t}?", "{T} is part of which continent?"],
          type="text", hint="the continent name only", check=(WD, "Q3624078", "P30", "item", False), example="france, japan"),
    Topic("countries-currency", "countries", "countries with one-word names", "currency", "official currency",
          ["What is the currency of {t}?", "Which money is used in {t}?", "{T}'s official currency is?"],
          type="text", hint="the currency name only", check=(WD, "Q3624078", "P38", "item", False), example="france, japan"),
    Topic("countries-language", "countries", "countries with one-word names", "language", "main official language",
          ["What is the main official language of {t}?", "Which language is mostly spoken in {t}?",
           "{T}: official language?"],
          type="text", hint="one language name", check=(WD, "Q3624078", "P37", "item", False), example="france, japan"),
    Topic("cities-country", "cities", "big world cities with one-word names", "country", "country it is in",
          ["Which country is the city {t} in?", "{T} is a city in what country?", "In which country would you find {t}?"],
          type="text", hint="the country name only", check=(WD, "Q515", "P17", "item", True), example="paris, tokyo"),
    Topic("mountains-elevation", "mountains", "famous mountains known by one word", "elevation", "height above sea level",
          ["How high is {t} (the mountain) above sea level?", "What is the elevation of {t}, in metres?",
           "How tall is the mountain {t}?"],
          hint="a number in metres", tol=0.02, check=(WD, "Q8502", "P2044", "quantity", True), example="everest, kilimanjaro",
          prefixes=["Mount {T}"]),
    Topic("rivers-length", "rivers", "major rivers known by one word", "length", "length",
          ["How long is the {t} river?", "What is the length of the river {t}, in km?", "The {t}: how many kilometres long?"],
          hint="a number in km", tol=0.05, check=(WD, "Q4022", "P2043", "quantity", True), example="nile, danube",
          prefixes=["{T} River", "River {T}"]),
    # --- building --------------------------------------------------------------------------------------------
    Topic("woods-janka", "woods", "woods used in building and furniture", "janka", "Janka hardness",
          ["What is the Janka hardness of {t} wood?", "How hard is {t} lumber on the Janka scale, in lbf?",
           "{T} (wood): Janka rating?"],
          hint="a number in lbf", tol=0.05, example="oak, maple", cue=["hard", "dent"]),
    Topic("insulation-rvalue", "insulation", "kinds of building insulation with one-word names", "rvalue", "R-value per inch",
          ["What is the R-value per inch of {t} insulation?", "How much R-value does one inch of {t} give?",
           "{T} insulation: R per inch?"],
          hint="one number (R per inch, US units)", tol=0.1, example="fiberglass, cellulose", cue=["insulat", "r value", "rvalue", "resist"]),
    Topic("units-metric", "units", "everyday units of measurement (length, weight, volume, area)", "metric",
          "size of one of it in metric (SI) units",
          ["How much is one {t} in metric units?", "Convert 1 {t} to metres, kilograms, litres or square metres.",
           "One {t} equals how many of the matching metric unit?"],
          hint="a number and a metric unit", tol=0.01, cue=["metric", "metres", "meters", "kilograms", "centimetres", "centimeters", "convert", "litres", "liters"], check=(WD, "Q47574", "P2370", "quantity", True), example="inch, pound"),
    # --- everyday --------------------------------------------------------------------------------------------
    Topic("inventions-year", "inventions", "famous inventions known by one word", "invented", "year it was invented",
          ["In what year was the {t} invented?", "When was the first {t} made (year)?", "{T}: year of invention?"],
          hint="a year", tol=0, check=(WD, None, "P575", "year", False), example="telephone, radio"),
    Topic("foods-calories", "foods", "common foods with one-word names", "calories", "calories per 100 grams",
          ["How many calories are in 100 grams of {t}?", "Calories per 100 g of {t}?", "{T}: kcal per 100 grams?"],
          hint="a number of kcal", tol=0.1, example="apple, rice", cue=["energy", "fattening"]),
    Topic("sports-players", "sports", "team sports with one-word names", "players", "players per team on the field at once",
          ["How many players does each team have on the field in {t}?", "In {t}, how many players per side play at once?",
           "{T}: players per team in play?"],
          hint="a whole number", tol=0, example="soccer, basketball", cue=["team", "side", "many"]),
    Topic("instruments-family", "instruments", "musical instruments with one-word names", "family",
          "instrument family (string, woodwind, brass, percussion or keyboard)",
          ["Is the {t} a string, woodwind, brass, percussion or keyboard instrument?", "Which instrument family is the {t} in?",
           "{T}: string, woodwind, brass, percussion or keyboard?"],
          type="text", hint="one word: string, woodwind, brass, percussion or keyboard", example="violin, trumpet",
          aliases={"strings": "string", "woodwinds": "woodwind", "keyboards": "keyboard"}, cue=["kind", "type", "group", "section"]),
]

BY_ID = {t.id: t for t in TOPICS}


def pick(ids):
    """'all' or a list of ids / zones -> topics."""
    if ids in (None, "", "all"):
        return list(TOPICS)
    if isinstance(ids, str):
        ids = [s.strip() for s in ids.split(",") if s.strip()]
    out = [t for t in TOPICS if t.id in ids or t.zone in ids]
    missing = [i for i in ids if i not in BY_ID and not any(t.zone == i for t in TOPICS)]
    if missing:
        raise SystemExit("unknown topics: " + ", ".join(missing))
    return out
