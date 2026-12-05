"""No evidence, no finding. Quotes are exact sentences from a source document."""
import re


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.])\s+(?=[A-Z(])", text) if s.strip()]


def find_quote(rec, doc_id, *terms):
    """First sentence in doc_id that mentions all terms (case-insensitive)."""
    doc = rec["_docs"].get(doc_id)
    if not doc:
        return None
    for s in sentences(doc["text"]):
        if all(t.lower() in s.lower() for t in terms):
            return {"source": doc_id, "quote": s}
    return None


def find_any(rec, *terms):
    """Search every document, in order."""
    for doc_id in rec["_docs"]:
        q = find_quote(rec, doc_id, *terms)
        if q:
            return q
    return None


def verify(rec, ev):
    doc = rec["_docs"].get(ev.get("source"))
    return bool(doc) and ev.get("quote", "") in doc["text"]


def item_quote(rec, item):
    """Quote for one medication list item: its source document, by drug name, then by first word."""
    return (find_quote(rec, item["source"], item["drug"])
            or find_quote(rec, item["source"], item["drug"].split()[0]))
