"""Drug name -> ingredient. Local map first; RxNorm only when RXNORM=1 and the name is unknown."""
import json
import os
import urllib.parse
import urllib.request

from .tables import BRANDS, CLASSES, SALT_WORDS

CACHE = os.path.join(os.path.dirname(__file__), "rxnorm_cache.json")
_KNOWN = set().union(*CLASSES.values()) | set(BRANDS.values())


def same_drug_name(left, right):
    left, right = left.strip().casefold(), right.strip().casefold()
    if not left or not right:
        return False
    a, b = left.split(), right.split()
    return left == right or (min(len(a), len(b)) == 1 and a[0] == b[0])


def _local(name):
    n = name.lower().strip()
    if n in BRANDS:
        return BRANDS[n]
    words = [w for w in n.replace(",", " ").split() if w not in SALT_WORDS]
    base = " ".join(words)
    return BRANDS.get(base, base)


def _rxnorm(name):
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if name in cache:
        return cache[name]
    base = "https://rxnav.nlm.nih.gov/REST"
    try:
        q = urllib.parse.quote(name)
        ids = json.load(urllib.request.urlopen(f"{base}/rxcui.json?name={q}&search=2", timeout=4))
        rxcui = ids["idGroup"]["rxnormId"][0]
        rel = json.load(urllib.request.urlopen(f"{base}/rxcui/{rxcui}/related.json?tty=IN", timeout=4))
        ing = rel["relatedGroup"]["conceptGroup"][0]["conceptProperties"][0]["name"].lower()
    except Exception:
        return None
    cache[name] = ing
    json.dump(cache, open(CACHE, "w"), indent=1)
    return ing


def ingredient(name):
    local = _local(name)
    if local in _KNOWN or os.getenv("RXNORM") != "1":
        return local
    return _rxnorm(name) or local


def classes_of(ing):
    return {c for c, members in CLASSES.items() if ing in members}
