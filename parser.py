"""
parser.py — The NLP Engine for Diabetes Text Structurer
========================================================

This module contains all the extraction functions.  Each function takes
a single string (a clinical sentence) and returns a Python dictionary
or list of extracted values.

Techniques used
---------------
* **Regular expressions (regex)** — for numeric values with units
  (glucose, A1C, doses) and for date/time phrases.
* **Keyword matching** — for symptoms, medication names, test names,
  and action verbs (started, stopped, increased, decreased).

No machine learning, no APIs, no databases — just pure Python string
processing so the code is easy to follow for beginners.

How to use
----------
    >>> from parser import parse_clinical_text
    >>> result = parse_clinical_text("Fasting glucose was 145 mg/dL.")
    >>> print(result)
"""

# ── Standard‑library imports ────────────────────────────────────────
import re  # regex — the workhorse of this whole project


# ====================================================================
# 1.  REFERENCE LISTS  (used by the keyword‑matching functions)
# ====================================================================

# Common symptoms reported by diabetes patients.
# We store them in lowercase so we can do case‑insensitive matching.
# Longer phrases come first so the substring‑dedup logic in
# extract_symptoms() keeps the most specific match.
SYMPTOM_KEYWORDS = [
    # ── Classic diabetes symptoms ──
    "increased thirst",
    "excessive thirst",       # alternate phrasing of polydipsia
    "frequent urination",
    "blurred vision",
    "fatigue",
    "weight loss",
    "unexplained weight loss", # progressive loss without dieting
    "weight gain",
    "polyuria",               # medical term for frequent urination
    "polydipsia",             # medical term for excessive thirst
    # ── Neuropathic symptoms ──
    "numbness",
    "tingling",
    "numbness in feet",
    "numbness in hands",
    "numb feet",              # shorter colloquial variant
    "pins and needles",       # patient‑reported neuropathy description
    "neuropathy",             # general nerve damage term
    "neuropathic symptoms",   # adjective form used in clinical summaries
    "neuropathic",            # standalone adjective (e.g. "neuropathic pain")
    # ── Glycemic conditions ──
    "severe hyperglycemia",   # dangerously high blood sugar
    "hyperglycemia",          # elevated blood sugar (general)
    # ── Gastrointestinal symptoms ──
    "nausea",
    "vomiting",               # common in DKA or severe hyperglycemia
    "diarrhea",               # side effect of metformin / infections
    # ── Cardiovascular symptoms ──
    "palpitations",           # heart racing; seen with autonomic neuropathy
    "chest discomfort",       # atypical angina phrasing
    "chest pain",             # classic angina phrasing
    "congestion",             # may indicate fluid overload / heart failure
    # ── Phenotype / body‑type descriptors ──
    # These aren't symptoms per se, but clinicians note them as relevant
    # context for atypical diabetes presentations.
    "lean athletic",          # combined descriptor
    "lean phenotype",         # body‑type classification
    "athletic phenotype",     # body‑type classification
    # ── Other ──
    "dizziness",
    "slow healing",
    "dry mouth",
]

# Common diabetes‑related medications.
# Includes both generic names and common brand names so the parser
# can recognise either form in a clinical note.
# Stored in lowercase for case‑insensitive matching.
MEDICATION_KEYWORDS = [
    # ── Oral anti‑diabetics ──
    "metformin",
    "glipizide",
    "pioglitazone",
    "sitagliptin",
    "empagliflozin",
    "glimepiride",
    "canagliflozin",
    "metsunix",               # combination / brand medication
    # ── Insulins (generic names) ──
    "insulin glargine",       # long‑acting basal insulin
    "insulin lispro",         # rapid‑acting mealtime insulin
    "insulin aspart",         # rapid‑acting mealtime insulin
    # ── Insulins (clinical shorthand) ──
    # These catch common phrasing like "started rapid-acting insulin"
    # or "continued basal insulin at night".
    "rapid-acting insulin",   # general term for mealtime insulin
    "rapid insulin",          # abbreviated clinical shorthand
    "basal insulin",          # long‑acting background insulin
    "insulin",                # generic catch‑all (listed LAST so more
                              #   specific entries match first)
    # ── Insulins (brand names) ──
    "humalog",                # brand name for insulin lispro
    "lantus",                 # brand name for insulin glargine
    # ── GLP‑1 receptor agonists ──
    "dulaglutide",
    "liraglutide",
    # ── Supportive / adjunct medications ──
    "gabapentin",             # neuropathic pain
    "lisinopril",             # ACE inhibitor — renal protection
    "atorvastatin",           # statin — cardiovascular risk
]

# Common medical tests ordered for diabetic patients.
# Includes both routine diabetes labs and cardiac workup tests
# that are frequently ordered for patients with comorbidities.
MEDICAL_TEST_KEYWORDS = [
    # ── Routine diabetes labs ──
    "comprehensive metabolic panel",
    "lipid panel",
    "urine microalbumin",
    "kidney function test",
    "fasting blood glucose",
    "hemoglobin a1c",
    "thyroid panel",
    "complete blood count",
    # ── Endocrine / autoimmune labs ──
    "c-peptide",              # measures endogenous insulin production
    "antibody panel",         # general autoimmune screening
    "autoimmune antibody panel",  # specific panel for Type 1 markers
    # ── Cardiac diagnostic tests ──
    "troponin",               # cardiac enzyme — rule out MI
    "ekg",                    # electrocardiogram
    "echocardiogram",         # ultrasound of the heart
    "holter monitor",         # 24‑48 h ambulatory heart rhythm monitor
    "stress test",            # exercise or pharmacologic cardiac stress
    "coronary ct",            # CT angiography of coronary arteries
    "calcium score",          # coronary artery calcium quantification
    # ── Diabetes monitoring devices ──
    "cgm",                    # continuous glucose monitor
    # ── Physical exams ──
    "eye exam",
    "foot exam",
]


# ====================================================================
# 2.  EXTRACTION FUNCTIONS
# ====================================================================

# ── 2a.  Glucose values ─────────────────────────────────────────────

def extract_glucose(text: str) -> list[dict]:
    """
    Find glucose readings in the text.

    Looks for patterns like:
        "glucose of 210 mg/dL"
        "glucose 145 mg/dL"
        "glucose was 130 mg/dL"
        "glucose today is 118 mg/dL"

    Returns a list of dicts, each with:
        {"value": <int or float>, "unit": "mg/dL", "context": <matched phrase>}
    """
    # The regex explained piece‑by‑piece:
    #   glucose             — literal word
    #   [\s\w]*?            — optional filler words (of, was, is, today is …)
    #   (\d+\.?\d*)         — the numeric value  (group 1)
    #   \s*                 — optional whitespace
    #   (mg/dL|mg/dl|mmol/L) — the unit           (group 2)
    pattern = r"glucose[\s\w]*?(\d+\.?\d*)\s*(mg/dL|mg/dl|mmol/L)"

    matches = re.finditer(pattern, text, re.IGNORECASE)

    results = []
    for match in matches:
        results.append({
            "value": float(match.group(1)),   # the number
            "unit": match.group(2),           # the unit string
            "context": match.group(0),        # the full matched phrase
        })

    return results


# ── 2b.  A1C values ─────────────────────────────────────────────────

def extract_a1c(text: str) -> list[dict]:
    """
    Find A1C (hemoglobin A1C) percentages in the text.

    Patterns matched:
        "A1C result is 8.5%"          → [8.5]
        "A1C is 7.2%"                 → [7.2]
        "A1C improved from 12.96% to 8.8% … to 6.8%"  → [12.96, 8.8, 6.8]

    FIX (v2): The original regex only captured the FIRST percentage
    after "A1C" because the lazy quantifier stopped at the first
    number.  The new approach is:
        Step 1 — check if the sentence mentions "A1C" at all.
        Step 2 — if yes, grab ALL "<number>%" patterns in the sentence.
    This way "A1C improved from 12.96% to 8.8% and later to 6.8%"
    correctly returns three values instead of one.

    Returns a list of dicts:
        {"value": <float>, "context": <matched phrase>}
    """
    # Step 1: Does this sentence mention A1C at all?
    if not re.search(r"(?:Hb)?A1C", text, re.IGNORECASE):
        return []  # no A1C mention → nothing to extract

    # Step 2: Find every "<number>%" in the sentence.
    # Since we already confirmed A1C is mentioned, every percentage
    # in the sentence is an A1C reading (this is a safe assumption
    # for short clinical sentences).
    pct_pattern = r"(\d+\.?\d*)\s*%"

    results = []
    for match in re.finditer(pct_pattern, text):
        results.append({
            "value": float(match.group(1)),
            "context": match.group(0).strip(),
        })

    return results


# ── 2c.  Symptoms ───────────────────────────────────────────────────

def extract_symptoms(text: str) -> list[str]:
    """
    Scan the text for known diabetes‑related symptoms.

    Uses simple substring matching against SYMPTOM_KEYWORDS.
    Returns a list of symptom strings found.
    """
    text_lower = text.lower()  # normalize to lowercase once

    found = []
    for symptom in SYMPTOM_KEYWORDS:
        if symptom in text_lower:
            found.append(symptom)

    # Remove duplicates that are substrings of longer matches.
    # Example: "numbness" is inside "numbness in feet" — keep only
    # the longer, more specific match when both appear.
    cleaned = []
    for symptom in found:
        # Keep the symptom only if NO other found symptom is a
        # longer string that contains it.
        is_substring_of_another = any(
            symptom != other and symptom in other
            for other in found
        )
        if not is_substring_of_another:
            cleaned.append(symptom)

    return cleaned


# ── 2d.  Medications ────────────────────────────────────────────────

def extract_medications(text: str) -> list[dict]:
    """
    Find medication names and, where possible, their doses.

    For each medication found, we also try to grab the dose that
    immediately follows the name (e.g. "metformin 500 mg").

    Returns a list of dicts:
        {"name": <str>, "dose": <str or None>}
    """
    text_lower = text.lower()
    results = []

    for med in MEDICATION_KEYWORDS:
        if med in text_lower:
            # Try to capture the dose right after the medication name.
            # Pattern: medication_name  <number>  <unit words>
            #   e.g. "metformin 1000 mg twice daily"
            dose_pattern = (
                re.escape(med)                       # literal med name
                + r"\s+"                             # whitespace
                + r"(\d+\.?\d*\s*(?:mg|units?|mcg)"  # number + unit
                + r"(?:\s+\w+)*?)"                   # optional trailing words
            )
            dose_match = re.search(dose_pattern, text_lower)

            results.append({
                "name": med,
                "dose": dose_match.group(1).strip() if dose_match else None,
            })

    return results


# ── 2e.  Medication started / stopped ────────────────────────────────
#
# FIX (v2): The original functions searched the ENTIRE sentence after
# the action verb, which caused false positives.  For example:
#     "Rapid insulin was discontinued and patient started sitagliptin"
# would incorrectly mark sitagliptin as STOPPED because the old code
# looked 30 characters past the "discontinued" match — far enough to
# reach "sitagliptin".
#
# The fix: only search the text captured by the regex group (the words
# immediately after the verb), NOT an arbitrary window of the full
# sentence.  We also split on common sentence connectors ("and", ".",
# ",", "but") so we don't bleed into unrelated clauses.

def _limit_to_clause(fragment: str) -> str:
    """
    Trim a text fragment at the first sentence connector so we only
    look at the clause directly attached to the action verb.

    Example:
        "rapid insulin and patient started …"
        → "rapid insulin"  (stops at "and")

        "sitagliptin-metformin combination therapy twice daily while continuing …"
        → "sitagliptin-metformin combination therapy twice daily"
    """
    # Split on common clause boundaries.
    # "while" is important — it prevents "while continuing basal insulin"
    # from being attributed to a "started" or "discontinued" verb.
    for sep in [" and ", " but ", ". ", ", ", " while ", " then "]:
        fragment = fragment.split(sep)[0]
    return fragment.strip()


def extract_medication_started(text: str) -> list[str]:
    """
    Detect medications that were *started* in this note.

    Looks for phrases like:
        "Started patient on glipizide"
        "started gabapentin"
        "started insulin lispro"
        "started sitagliptin-metformin combination therapy"
    """
    # Pattern: "started" … then a medication name within the same clause
    pattern = r"start(?:ed|ing)\s+(?:patient\s+on\s+)?(\w[\w\s-]*)"
    started = []

    for match in re.finditer(pattern, text, re.IGNORECASE):
        # Only search in the clause immediately after "started"
        fragment = _limit_to_clause(match.group(1).lower())
        for med in MEDICATION_KEYWORDS:
            if med in fragment:
                if med not in started:
                    started.append(med)

    return started


def extract_medication_stopped(text: str) -> list[str]:
    """
    Detect medications that were *stopped / discontinued* in this note.

    Looks for phrases like:
        "Discontinued pioglitazone"
        "Stopped glipizide"
        "Rapid insulin was discontinued"

    Also handles passive voice ("X was discontinued") by looking at
    the words BEFORE the verb when the capture group after it is empty
    or contains no known medication.
    """
    stopped = []

    # ── Active voice: "discontinued <medication>" ──
    active_pattern = r"(?:discontinue[d]?|stop(?:ped|ping)?)\s+(\w[\w\s-]*)"
    for match in re.finditer(active_pattern, text, re.IGNORECASE):
        fragment = _limit_to_clause(match.group(1).lower())
        for med in MEDICATION_KEYWORDS:
            if med in fragment:
                if med not in stopped:
                    stopped.append(med)

    # ── Passive voice: "<medication> was discontinued" ──
    # This catches "Rapid insulin was discontinued" where the med
    # appears BEFORE the verb.
    passive_pattern = r"(\w[\w\s-]*?)\s+(?:was|were)\s+(?:discontinued|stopped)"
    for match in re.finditer(passive_pattern, text, re.IGNORECASE):
        fragment = _limit_to_clause(match.group(1).lower())
        for med in MEDICATION_KEYWORDS:
            if med in fragment:
                if med not in stopped:
                    stopped.append(med)

    return stopped


# ── 2f.  Dose changes ───────────────────────────────────────────────

def extract_dose_changes(text: str) -> list[dict]:
    """
    Find dose increases or decreases.

    Patterns:
        "Increased metformin dose from 500 mg to 1000 mg"
        "Decreased insulin from 20 units to 15 units"
        "Increased lisinopril from 10 mg to 20 mg"

    Returns a list of dicts:
        {"medication": <str>, "direction": "increased"/"decreased",
         "from_dose": <str>, "to_dose": <str>}
    """
    pattern = (
        r"(increase[d]?|decrease[d]?)\s+"       # direction
        r"([\w\s]+?)\s+"                         # medication name
        r"(?:dose\s+)?from\s+"                   # "from"
        r"(\d+\.?\d*\s*(?:mg|units?|mcg))\s+"    # old dose
        r"to\s+"                                 # "to"
        r"(\d+\.?\d*\s*(?:mg|units?|mcg))"       # new dose
    )

    matches = re.finditer(pattern, text, re.IGNORECASE)
    results = []

    for match in matches:
        med_fragment = match.group(2).strip().lower()

        # Try to match the fragment to a known medication name
        medication = med_fragment  # fallback: use raw text
        for med in MEDICATION_KEYWORDS:
            if med in med_fragment:
                medication = med
                break

        results.append({
            "medication": medication,
            "direction": match.group(1).lower(),
            "from_dose": match.group(3).strip(),
            "to_dose": match.group(4).strip(),
        })

    return results


# ── 2g.  Medical tests ──────────────────────────────────────────────

def extract_medical_tests(text: str) -> list[str]:
    """
    Find references to medical tests/labs mentioned in the text.

    Uses keyword matching against MEDICAL_TEST_KEYWORDS.
    Returns a list of test name strings.
    """
    text_lower = text.lower()
    found = []

    for test in MEDICAL_TEST_KEYWORDS:
        if test in text_lower:
            found.append(test)

    return found


# ── 2h.  Test results ───────────────────────────────────────────────

def extract_test_results(text: str) -> list[dict]:
    """
    Find test results with numeric values and units/qualitative results.

    Patterns:
        "shows 45 mg/L"
        "blood pressure 140/90"
        "result is normal"

    Returns a list of dicts:
        {"test_fragment": <str>, "value": <str>, "context": <str>}
    """
    results = []

    # Numeric results with units
    numeric_pattern = (
        r"([\w\s]{3,30}?)\s+"                       # preceding context
        r"(?:shows?|results?|is|was|of|level)\s+"    # bridge verb
        r"(\d+\.?\d*(?:/\d+)?)\s*"                   # number (or BP like 140/90)
        r"(mg/[dL]+|mg/L|mmol/L|%|mmHg)?"            # optional unit
    )
    for match in re.finditer(numeric_pattern, text, re.IGNORECASE):
        value_str = match.group(2)
        unit = match.group(3) or ""
        results.append({
            "test_fragment": match.group(1).strip(),
            "value": f"{value_str} {unit}".strip(),
            "context": match.group(0).strip(),
        })

    # Qualitative results (normal, abnormal, elevated, etc.)
    qual_pattern = r"([\w\s]{3,30}?)\s+(?:is|was|are|were)\s+(normal|abnormal|elevated|low|high|positive|negative)"
    for match in re.finditer(qual_pattern, text, re.IGNORECASE):
        results.append({
            "test_fragment": match.group(1).strip(),
            "value": match.group(2).lower(),
            "context": match.group(0).strip(),
        })

    return results


# ── 2i.  Timeline references ────────────────────────────────────────

def extract_timeline(text: str) -> list[str]:
    """
    Find time‑related phrases in the text.

    Examples:
        "last week", "over the past 3 months", "in 2 weeks",
        "next visit", "last visit", "today"

    Returns a list of matched timeline strings.
    """
    patterns = [
        r"(?:over\s+)?the\s+(?:past|last|next)\s+\d+\s+(?:day|week|month|year)s?",
        r"(?:last|next)\s+(?:week|month|visit|year)",
        r"in\s+\d+\s+(?:day|week|month|year)s?",
        r"\d+\s+(?:day|week|month|year)s?\s+ago",
        r"today",
        r"yesterday",
        r"this\s+(?:morning|afternoon|evening|week|month)",
    ]

    found = []
    for pat in patterns:
        for match in re.finditer(pat, text, re.IGNORECASE):
            found.append(match.group(0).strip())

    return found


# ====================================================================
# 3.  MASTER PARSE FUNCTION
# ====================================================================

def parse_clinical_text(text: str) -> dict:
    """
    Run ALL extractors on a single clinical text and return one
    consolidated dictionary.

    This is the main entry point that app.py calls.

    Parameters
    ----------
    text : str
        A clinical narrative sentence or short paragraph.

    Returns
    -------
    dict
        Keys:
            original_text, glucose, a1c, symptoms, medications,
            medication_started, medication_stopped, dose_changes,
            medical_tests, test_results, timeline
    """
    return {
        "original_text":       text,
        "glucose":             extract_glucose(text),
        "a1c":                 extract_a1c(text),
        "symptoms":            extract_symptoms(text),
        "medications":         extract_medications(text),
        "medication_started":  extract_medication_started(text),
        "medication_stopped":  extract_medication_stopped(text),
        "dose_changes":        extract_dose_changes(text),
        "medical_tests":       extract_medical_tests(text),
        "test_results":        extract_test_results(text),
        "timeline":            extract_timeline(text),
    }
