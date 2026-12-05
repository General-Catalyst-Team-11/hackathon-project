"""The only AI step: judge intent from documents, with exact quotes.

The model never creates a finding or names a drug. Code has already decided both;
judge() can only keep or suppress a candidate and explain it.

Backends (env JUDGE): stub (default, no network) or openai (any OpenAI-compatible
endpoint: vLLM on Modal or a hosted API). For openai set JUDGE_URL (base URL ending
in /v1), JUDGE_MODEL and, if needed, JUDGE_API_KEY.
"""
import json
import os
import re
import urllib.request

from .evidence import sentences, verify
from .normalize import same_drug_name

PROMPT = """You check medication changes in a patient's care transition.
Answer ONLY from the documents below. Do not use outside knowledge.
Question: {question}
Drug: {drug}

Reply with JSON only, no prose:
{{"answer": "intended" | "not_intended" | "unknown",
  "evidence": [{{"source": "<document id>", "quote": "<exact sentence copied from that document>"}}],
  "missing_information": ["<what a clinician would need to confirm>"],
  "explanation": "<one or two plain sentences>"}}
If no document states the intent, answer "unknown" and say what is missing.

Documents:
{docs}"""


def _docs_for(rec, drug):
    word = drug.split()[0].lower()
    return [d for d in rec["documents"] if word in d["text"].lower()]


def _stub(rec, question, drug, docs):
    word = drug.split()[0].lower()
    for d in docs:
        for s in sentences(d["text"]):
            low = s.lower()
            # The stop word must sit next to this drug, not elsewhere in the sentence.
            if re.search(rf"\b{word}\s+(\w+\s+){{0,2}}(was\s+)?(stopped|discontinued)\b", low) or \
               re.search(rf"\b(stop|discontinue)\s+{word}\b", low):
                return {"answer": "intended", "evidence": [{"source": d["id"], "quote": s}],
                        "missing_information": [], "explanation": f"A document records that {drug} was stopped."}
    return {"answer": "unknown", "evidence": [], "missing_information": [f"Whether stopping {drug} was intended"],
            "explanation": f"No document gives a reason to stop {drug}."}


def _openai(rec, question, drug, docs):
    body = {"model": os.environ["JUDGE_MODEL"], "temperature": 0,
            "messages": [{"role": "user", "content": PROMPT.format(
                question=question, drug=drug,
                docs="\n\n".join(f"[{d['id']}] {d['text']}" for d in docs))}]}
    req = urllib.request.Request(os.environ["JUDGE_URL"].rstrip("/") + "/chat/completions",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {os.getenv('JUDGE_API_KEY', 'none')}"})
    for _ in range(2):
        try:
            text = json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"]
            return json.loads(text[text.index("{"): text.rindex("}") + 1])
        except Exception:
            continue
    return None


BACKENDS = {"stub": _stub, "openai": _openai}
STOP_TERM = r"\b(?:stop|stopped|stopping|discontinue|discontinued|discontinuing|d/c|dc)\b"
_AUXILIARY = r"am|is|are|was|were|to|be|been|being|has|have|had|get|gets|got|gotten"
_NEGATOR = r"never|not|no\s+longer|\w+n['’]t"
_STOP_NEGATION = re.compile(rf"\b(?:{_NEGATOR}|no)\s+(?:(?:{_AUXILIARY}|permanently)\s+)*\Z", re.I)
_CONCENTRATION_DENOMINATOR = (
    r"(?:\d+(?:\.\d+)?\s*)?(?:[mcdµμu]?l|cc|(?:milli|micro|deci|centi)?lit(?:er|re)s?|"
    r"mg|g|kg|(?:milli|kilo)?grams?)\b"
)
_MEDICATION_SUFFIX = (
    r"(?:\s+\d+(?:\.\d+)?\s*(?:mcg|mg|g|ml|units?|iu|u)\b)?"
    r"(?:\s+(?:daily|nightly|weekly|once daily|twice daily|three times daily|"
    r"every \d+ hours?|bid|tid|qid|qhs|prn)\b)?"
    r"(?=\s*(?:$|[.,;:!?()\]])|\s+(?:and|but|at|on|now|today|before|after|following|because|due to)\b"
    rf"|\s+per\b(?!\s+{_CONCENTRATION_DENOMINATOR}))"
)


def _stop_matches(quote, drug):
    for candidate in dict.fromkeys((drug, drug.split()[0])):
        name = rf"\b{re.escape(candidate)}\b"
        for match in re.finditer(
            rf"{name}\s+(?:(?:was|is|has been|had been)\s+)?(?:permanently\s+)?(?P<after_name>{STOP_TERM})"
            rf"|(?P<before_name>{STOP_TERM})\s+{name}{_MEDICATION_SUFFIX}",
            quote, re.I
        ):
            if not _STOP_NEGATION.search(quote, 0, match.start(match.lastgroup)):
                yield match


def _switch_includes_stop(quote, switch, start, end):
    if switch.start() <= start and end <= switch.end():
        return True
    if switch.end() <= start:
        return bool(re.fullmatch(r"\s*,?\s*(?:after|following)\s+", quote[switch.end():start], re.I))
    return end <= switch.start() and bool(
        re.search(r"\b(?:after|following)\s+$", quote[:start], re.I)
        and re.fullmatch(r"[^,;.!?]*,\s*", quote[end:switch.start()])
    )


def _switch_is_negated(prefix, suffix):
    adverb = r"\w+ly|ever|yet|just"
    negation = re.search(
        rf"\b(?:{_NEGATOR})\s+(?:(?:{_AUXILIARY}|{adverb})\s+)*\Z",
        prefix, re.I
    )
    if not negation:
        return False
    focus_adverb = r"merely|simply|only|just|solely|purely|exclusively"
    sentence_text = r"(?:[^.!?;]|\.(?=\d))*"
    trailing_qualifier = r"(?:before|after|at|on|during|prior\s+to)\s+\w"
    additive_marker = rf"(?:also|as\s+well|additionally)\b|too\b(?=\s*(?:[.,;:!?]|\Z)|\s+{trailing_qualifier})"
    return not (
        re.fullmatch(rf"not\s+(?:{focus_adverb})\s+(?:(?:{_AUXILIARY})\s+)*", negation[0], re.I)
        and re.match(rf"{sentence_text}\bbut\b{sentence_text}\b(?:{additive_marker})", suffix, re.I)
    )


def quotes_switch(quote, outgoing, incoming=None, *, stop_quote=None):
    stop_span = None
    stop_actions = []
    if stop_quote is not None:
        start = quote.find(stop_quote)
        if start == -1:
            return False
        stop_span = (start, start + len(stop_quote))
        stop_actions = [(start + m.start(), start + m.end()) for m in _stop_matches(stop_quote, outgoing)]
    replacement = r"\w" if incoming is None else rf"\b{re.escape(incoming)}\b{_MEDICATION_SUFFIX}"
    for candidate in dict.fromkeys((outgoing, outgoing.split()[0])):
        name = rf"(?P<outgoing>\b{re.escape(candidate)}\b)"
        for pattern in (
            rf"{name}\s+(?:{STOP_TERM}\s+and\s+)?(?:was\s+)?(?P<verb>replaced)\s+by\s+{replacement}",
            rf"\b(?P<verb>switched|changed)\s+(?:from\s+)?{name}\s+to\s+{replacement}",
            rf"\b(?P<verb>replaced)\s+{name}\s+with\s+{replacement}",
            rf"{STOP_TERM}\s+{name}\s+and\s+(?P<verb>replaced)\s+(?:it\s+)?with\s+{replacement}",
        ):
            for match in re.finditer(pattern, quote, re.I):
                if _switch_is_negated(quote[:match.start("verb")], quote[match.end():]):
                    continue
                if stop_actions:
                    if all(_switch_includes_stop(quote, match, start, end) for start, end in stop_actions):
                        return True
                elif stop_span is None or (
                    stop_span[0] < match.end("outgoing") and match.start("outgoing") < stop_span[1]
                ):
                    return True
    return False


def quotes_stop(quote, drug):
    return next(_stop_matches(quote, drug), None) is not None or quotes_switch(quote, drug)


def judge(rec, question, drug):
    docs = _docs_for(rec, drug)
    out = BACKENDS[os.getenv("JUDGE", "stub")](rec, question, drug, docs)
    if not out or out.get("answer") not in ("intended", "not_intended", "unknown"):
        out = {"answer": "unknown", "evidence": [], "missing_information": [f"Whether stopping {drug} was intended"],
               "explanation": "The model did not return a usable answer."}
    # Guard: drop any quote that is not an exact substring of its document.
    out["evidence"] = [e for e in out.get("evidence", []) if verify(rec, e)]
    if out["answer"] == "intended" and not out["evidence"]:
        out["answer"] = "unknown"
        out.setdefault("missing_information", []).append(f"Whether stopping {drug} was intended")
    return out


def shared_intent(rec, drug, stage):
    for fact in rec["_shared_facts"]:
        if fact["kind"] != "medication" or fact["action"] != "stop" or fact["stage"] != stage:
            continue
        extracted = fact["drug"].strip()
        if not same_drug_name(extracted, drug):
            continue
        matched_name = max((extracted, drug.strip()), key=lambda name: len(name.split()))
        ev = {"source": fact["document"], "quote": fact["quote"]}
        if verify(rec, ev) and quotes_stop(ev["quote"], matched_name):
            return {"answer": "intended", "evidence": [ev]}
    return {"answer": "unknown", "evidence": [],
            "missing_information": [f"Whether stopping {drug} was intended"],
            "explanation": f"No verified stop for {drug} was extracted at this transition."}
