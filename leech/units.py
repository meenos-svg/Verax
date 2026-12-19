"""
Numbers and units for the leech: read "7.87 g/cm³" or "1,538 °C", turn it into the kind's one unit, and write it the
way the phone app files it ("7.87 g/cm3", "1538 c"). The short units and the one unit per kind match the app's
TinyFacts (UNIT_FOR, TEMPS), so a leech card looks like a Wikidata card.
"""
import math
import re

# every way a unit gets written -> the app's short unit
ALIASES = {
    "g/cm3": "g/cm3", "g/cm^3": "g/cm3", "g/cm³": "g/cm3", "g/cc": "g/cm3", "g cm-3": "g/cm3", "grams per cubic centimeter": "g/cm3",
    "grams per cubic centimetre": "g/cm3", "gram per cubic centimetre": "g/cm3", "gram per cubic centimeter": "g/cm3",
    "kg/m3": "kg/m3", "kg/m^3": "kg/m3", "kg/m³": "kg/m3", "kilograms per cubic meter": "kg/m3", "kilogram per cubic metre": "kg/m3",
    "kilogram per cubic meter": "kg/m3",
    "g/l": "g/l", "g/ml": "g/ml", "kg/l": "kg/l", "lb/ft3": "lb/ft3", "lb/ft^3": "lb/ft3", "lb/ft³": "lb/ft3", "pcf": "lb/ft3",
    "pounds per cubic foot": "lb/ft3",
    "°c": "c", "ºc": "c", "c": "c", "degc": "c", "deg c": "c", "celsius": "c", "degrees celsius": "c", "degree celsius": "c",
    "°f": "f", "f": "f", "fahrenheit": "f", "degrees fahrenheit": "f", "degree fahrenheit": "f",
    "k": "k", "kelvin": "k", "kelvins": "k",
    "km": "km", "kilometers": "km", "kilometres": "km", "kilometer": "km", "kilometre": "km",
    "m": "m", "meters": "m", "metres": "m", "meter": "m", "metre": "m",
    "cm": "cm", "centimeters": "cm", "centimetres": "cm", "centimeter": "cm", "centimetre": "cm",
    "mm": "mm", "millimeters": "mm", "millimetres": "mm", "millimeter": "mm", "millimetre": "mm",
    "mi": "mi", "miles": "mi", "mile": "mi", "ft": "ft", "feet": "ft", "foot": "ft", "in": "in", "inch": "in", "inches": "in",
    "yd": "yd", "yard": "yd", "yards": "yd",
    "km2": "km2", "km²": "km2", "km^2": "km2", "sq km": "km2", "square kilometers": "km2", "square kilometres": "km2",
    "square kilometre": "km2", "square kilometer": "km2", "sq mi": "sq mi", "square miles": "sq mi", "square mile": "sq mi",
    "ha": "ha", "hectares": "ha", "hectare": "ha", "m2": "m2", "m²": "m2", "square metre": "m2", "square meter": "m2",
    "days": "days", "day": "days", "d": "days", "years": "years", "year": "years", "yr": "years", "yrs": "years", "annum": "years",
    "earth days": "days", "earth years": "years", "hours": "hours", "hour": "hours", "h": "hours",
    "u": "u", "amu": "u", "da": "u", "dalton": "u", "daltons": "u", "atomic mass units": "u", "atomic mass unit": "u",
    "unified atomic mass unit": "u",
    "g/mol": "g/mol", "g mol-1": "g/mol", "g·mol−1": "g/mol", "g·mol-1": "g/mol", "grams per mole": "g/mol", "gram per mole": "g/mol",
    "kg/mol": "kg/mol", "kilogram per mole": "kg/mol",
    "mohs": "mohs", "lbf": "lbf", "pounds-force": "lbf", "pound-force": "lbf", "pounds": "lbf", "pound": "lbf", "lb": "lbf", "lbs": "lbf",
    "n": "n", "newtons": "n", "newton": "n", "kn": "kn",
    "kg": "kg", "kilograms": "kg", "kilogram": "kg", "g": "g", "grams": "g", "gram": "g",
    "l": "l", "liters": "l", "litres": "l", "liter": "l", "litre": "l", "ml": "ml", "milliliters": "ml", "millilitres": "ml",
    "m3": "m3", "m³": "m3", "cubic meters": "m3", "cubic metres": "m3", "cubic meter": "m3", "cubic metre": "m3",
    "kcal": "kcal", "calories": "kcal", "calorie": "kcal", "cal": "kcal", "kilocalories": "kcal",
    "kmh": "km/h", "km/h": "km/h", "kph": "km/h", "mph": "mph", "m/s": "m/s",
}

# the kind's one unit, and what each other unit is worth in it
DIMS = {
    "density": ("g/cm3", {"g/cm3": 1.0, "kg/m3": 0.001, "g/l": 0.001, "kg/l": 1.0, "g/ml": 1.0, "lb/ft3": 0.0160185}),
    "mass": ("u", {"u": 1.0, "g/mol": 1.0}),
    "molar": ("g/mol", {"g/mol": 1.0, "kg/mol": 1000.0, "u": 1.0}),
    "area": ("km2", {"km2": 1.0, "sq mi": 2.589988, "ha": 0.01}),
    "length": ("km", {"km": 1.0, "m": 0.001, "mi": 1.609344}),
    "radius": ("km", {"km": 1.0, "m": 0.001, "mi": 1.609344}),
    "elevation": ("m", {"m": 1.0, "ft": 0.3048, "km": 1000.0}),
    "orbit": ("days", {"days": 1.0, "years": 365.25, "hours": 1 / 24.0}),
    "hardness": ("mohs", {"mohs": 1.0, "": 1.0}),
    "janka": ("lbf", {"lbf": 1.0, "n": 0.224809, "kn": 224.809}),
    "lifespan": ("years", {"years": 1.0, "": 1.0}),
    "speed": ("km/h", {"km/h": 1.0, "mph": 1.609344, "m/s": 3.6}),
    "calories": ("kcal", {"kcal": 1.0, "": 1.0}),
    "rvalue": ("", {"": 1.0}),
    "number": ("", {"": 1.0}),
    "year": ("", {"": 1.0}),
    "invented": ("", {"": 1.0}),
    "atomic": ("", {"": 1.0}),
    "players": ("", {"": 1.0}),
}
TEMPS = {"melting", "boiling"}
# SI for "metric" (how much one of a unit is in SI): metre, kilogram, cubic metre, square metre
SI = {"m": ("m", 1.0), "cm": ("m", 0.01), "mm": ("m", 0.001), "km": ("m", 1000.0), "in": ("m", 0.0254), "ft": ("m", 0.3048),
      "yd": ("m", 0.9144), "mi": ("m", 1609.344), "kg": ("kg", 1.0), "g": ("kg", 0.001), "lbf": ("kg", 0.45359237),
      "l": ("m3", 0.001), "ml": ("m3", 1e-6), "m3": ("m3", 1.0), "km2": ("m2", 1e6), "ha": ("m2", 1e4), "m2": ("m2", 1.0),
      "sq mi": ("m2", 2589988.11)}

NUM = re.compile(r"[-−]?\d[\d,]*(?:\.\d+)?(?:\s*[x×]\s*10\^?\s*[-−]?\d+|[eE][-−]?\d+)?")


def unit_of(text):
    """'g/cm³' -> 'g/cm3'; '' when there is no unit; None when the unit isn't one we know."""
    u = re.sub(r"\s+", " ", text.strip().lower().strip(".").strip())
    if not u:
        return ""
    for cand in (u, u.rstrip("s"), u.replace("degrees ", "degree "), u.split(" (")[0]):
        if cand in ALIASES:
            return ALIASES[cand]
    return None


def read(text):
    """'about 1,538 °C (2,800 °F)' -> (1538.0, 'c'): the first number and the unit right after it. None: no number."""
    t = text.replace("\u2009", " ").replace("\u00a0", " ").replace("−", "-")
    m = NUM.search(t)
    if not m:
        return None
    raw = m.group(0).replace(",", "").replace(" ", "")
    sci = re.match(r"^(-?[\d.]+)[x×]10\^?(-?\d+)$", raw)
    try:
        val = float(sci.group(1)) * 10 ** int(sci.group(2)) if sci else float(raw)
    except ValueError:
        return None
    if val < 0 and m.start() > 0 and t[m.start() - 1].isalpha():   # "R-13" is R 13, not minus 13
        val = -val
    rest = re.split(r"[;,()\[\]]| or | and | at |\.\s", t[m.end():].strip())[0].strip()
    rest = re.sub(r"^(on the |degrees? )?(mohs)( scale)?", r"\2", rest, flags=re.I)
    words = rest.split()
    # the longest known unit at the start of what follows
    for n in range(min(4, len(words)), 0, -1):
        u = unit_of(" ".join(words[:n]))
        if u:
            return val, u
    return val, ""


def convert(kind, x, unit):
    """A number in [unit] -> (number, the kind's unit), or None if it can't be converted."""
    if kind in TEMPS:
        return {"c": (x, "c"), "k": (x - 273.15, "c"), "f": ((x - 32) * 5 / 9, "c")}.get(unit)
    if kind == "metric":
        si = SI.get(unit)
        return (x * si[1], si[0]) if si else None
    d = DIMS.get(kind)
    if not d:
        return x, unit
    f = d[1].get(unit)
    if f is None:
        return None
    return x * f, d[0]


def fmt(x, unit=""):
    """4 significant figures, no trailing zeros: (1537.85, 'c') -> '1538 c'."""
    if x == 0:
        s = "0"
    else:
        digits = 4 - int(math.floor(math.log10(abs(x)))) - 1
        r = round(x, digits)
        s = f"{r:.{digits}f}" if digits > 0 else f"{int(round(r))}"
        if "." in s:
            s = s.rstrip("0").rstrip(".")
    return (s + " " + unit).strip()


def close(a, b, tol):
    """Two numbers agree within a share [tol] of the bigger one (exactly, when tol is 0)."""
    if tol == 0:
        return abs(a - b) < 1e-9
    big = max(abs(a), abs(b))
    return big == 0 or abs(a - b) <= tol * big
