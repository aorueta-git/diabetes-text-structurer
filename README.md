# Diabetes Text Structurer

**A beginner-friendly Natural Language Processing (NLP) project for extracting structured clinical data from unstructured diabetes narratives — using only Python, regular expressions, and keyword matching.**

---

## Table of Contents

1. [Project Purpose](#project-purpose)
2. [How It Works](#how-it-works)
3. [What Gets Extracted](#what-gets-extracted)
4. [Project Structure](#project-structure)
5. [Getting Started](#getting-started)
6. [Example Input and Output](#example-input-and-output)
7. [NLP Techniques Explained](#nlp-techniques-explained)
8. [Limitations of Rule-Based NLP](#limitations-of-rule-based-nlp)
9. [Future Improvements](#future-improvements)
10. [For Instructors](#for-instructors)

---

## Project Purpose

Clinical notes written by doctors are **unstructured text** — free-form sentences that are easy for humans to read but difficult for computers to process. This project demonstrates how to convert those narratives into **structured Python dictionaries** that a program can analyze, search, and reason about.

The domain is **diabetes care**, where clinical notes commonly mention glucose readings, A1C lab values, medications, symptoms, and diagnostic tests. By focusing on a single medical domain, beginners can see how even simple NLP techniques produce useful results without machine learning, APIs, or databases.

### Learning Objectives

- Understand the difference between unstructured text and structured data
- Practice writing and reading **regular expressions** (regex)
- Implement **keyword matching** with Python lists and string operations
- Work with **dictionaries** and **lists** as structured output formats
- Recognize the strengths and limitations of rule-based NLP

---

## How It Works

The parser uses two complementary techniques to extract information:

### 1. Regular Expressions (Regex)

Regular expressions are pattern-matching rules that describe the *shape* of text rather than its exact content. They excel at finding values that follow predictable formats.

**Example — extracting a glucose reading:**

The clinical text `"random glucose of 358 mg/dL"` follows a pattern:
- The word `glucose`
- Some connecting words (`of`, `was`, `is`, etc.)
- A number (`358`)
- A unit (`mg/dL`)

The regex `glucose[\s\w]*?(\d+\.?\d*)\s*(mg/dL|mmol/L)` encodes this pattern. Each part means:

| Regex Fragment | What It Matches |
|---|---|
| `glucose` | The literal word "glucose" |
| `[\s\w]*?` | Optional filler words (spaces and word characters, as few as possible) |
| `(\d+\.?\d*)` | A number, possibly with a decimal point — **captured as group 1** |
| `\s*` | Optional whitespace |
| `(mg/dL\|mmol/L)` | The unit string — **captured as group 2** |

The parentheses create **capture groups** so we can extract just the number and unit from the full match.

### 2. Keyword Matching

Keyword matching checks whether any term from a predefined vocabulary list appears in the input text. It is simpler than regex but effective when the goal is *detecting presence* rather than *extracting values*.

**Example — detecting symptoms:**

```python
SYMPTOM_KEYWORDS = ["increased thirst", "frequent urination", "numbness", ...]

text_lower = text.lower()
for symptom in SYMPTOM_KEYWORDS:
    if symptom in text_lower:
        found.append(symptom)
```

The parser also includes **substring deduplication**: if both `"numbness"` and `"numbness in feet"` are found, only the more specific match (`"numbness in feet"`) is kept.

---

## What Gets Extracted

The parser extracts **10 categories** of clinical information:

| Category | Technique | Example Match |
|---|---|---|
| **Glucose values** | Regex | `glucose of 358 mg/dL` → `358.0 mg/dL` |
| **A1C values** | Regex | `A1C improved from 12.96% to 8.8%` → `[12.96, 8.8]` |
| **Symptoms** | Keyword matching | `increased thirst`, `numbness`, `palpitations` |
| **Medications** | Keyword + regex | `metformin 500 mg twice daily` |
| **Medication started** | Regex + keywords | `Started rapid-acting insulin` |
| **Medication stopped** | Regex + keywords | `Rapid insulin was discontinued` |
| **Dose changes** | Regex | `Increased metformin from 500 mg to 1000 mg` |
| **Medical tests** | Keyword matching | `holter monitor`, `c-peptide`, `coronary ct` |
| **Test results** | Regex | `antibody panel was negative`, `shows 45 mg/L` |
| **Timeline references** | Regex | `last week`, `in 2 weeks`, `over the past 3 months` |

---

## Project Structure

```
Diabetes Text Structurer/
├── app.py             # Main entry point with menu, display, and JSON export
├── parser.py          # All extraction functions (regex + keyword matching)
├── sample_texts.py    # 10 anonymized clinical sentences
├── requirements.txt   # Dependencies (standard library only)
└── README.md          # This file
```

| File | Role |
|---|---|
| `parser.py` | Contains the NLP engine: reference keyword lists, individual extraction functions, and the master `parse_clinical_text()` function |
| `sample_texts.py` | Stores 10 anonymized diabetes clinical sentences designed to exercise all extraction capabilities |
| `app.py` | Provides a text menu to parse all samples, enter interactive mode, or export to JSON |

---

## Getting Started

### Prerequisites

- **Python 3.10+** (uses `list[dict]` type hints)
- No external packages — everything uses the Python standard library

### Running the App

```bash
cd "Diabetes Text Structurer"
python3 app.py
```

### Menu Options

```
  [1] Parse all 10 sample sentences
  [2] Interactive mode (type your own)
  [3] Export results to JSON
  [4] Quit
```

---

## Example Input and Output

### Input

```
Lean athletic patient with lifelong near-daily exercise presented
after prolonged vomiting with random glucose of 358 mg/dL and A1C
of 12.96%.
```

### Structured Output

```
Glucose Values:
    • value: 358.0 | unit: mg/dL | context: glucose of 358 mg/dL
A1C Values:
    • value: 12.96 | context: 12.96%
Symptoms: vomiting, lean athletic
Medications: insulin
Medication Started: (none found)
Medication Stopped: (none found)
Dose Changes: (none found)
Medical Tests: (none found)
Test Results:
    • test_fragment: d vomiting with random glucose | value: 358 mg/dL
    • test_fragment: and A1C | value: 12.96 %
Timeline References: (none found)
```

### Multi-Value A1C Extraction

```
Input:  "A1C improved from 12.96% at diagnosis to 8.8% within weeks
         and later decreased to 6.8%."

Output: A1C Values:
            • value: 12.96 | context: 12.96%
            • value: 8.8   | context: 8.8%
            • value: 6.8   | context: 6.8%
```

The parser first checks whether `A1C` appears in the sentence, then captures **every** percentage value — not just the first one.

### Medication Start vs. Stop Detection

```
Input:  "Rapid insulin was discontinued. Patient started
         sitagliptin-metformin combination therapy twice daily
         while continuing basal insulin."

Output: Medication Started: metformin, sitagliptin
        Medication Stopped: rapid insulin, insulin
```

The parser uses **clause boundary detection** to prevent a medication mentioned after "started" from being attributed to "discontinued" in the same passage.

---

## NLP Techniques Explained

### Regular Expressions (Regex)

Regex is the primary tool for extracting **structured values** — numbers with units, percentages, and dose information. The Python `re` module provides:

- `re.search()` — find the first match in a string
- `re.finditer()` — find all matches, returning an iterator
- `re.IGNORECASE` — match regardless of capitalization

**Key patterns used in this project:**

| Pattern | Purpose | Example |
|---|---|---|
| `\d+\.?\d*` | Match integers or decimals | `358`, `12.96` |
| `\s*` | Match optional whitespace | Spaces between value and unit |
| `[\s\w]*?` | Match filler words (lazy) | `"of"`, `"was"`, `"today is"` |
| `(?:...)` | Non-capturing group | Group alternatives without creating a capture |
| `re.escape()` | Escape special characters in medication names | Makes `"rapid-acting insulin"` safe for regex |

### Keyword Matching

Keyword matching uses curated vocabulary lists and Python's `in` operator for substring detection. This project maintains three lists:

- **`SYMPTOM_KEYWORDS`** — 30+ symptoms from classic diabetes signs to cardiac and neuropathic symptoms
- **`MEDICATION_KEYWORDS`** — 20+ medications including generic names, brand names, and clinical shorthand
- **`MEDICAL_TEST_KEYWORDS`** — 20+ tests from routine labs to cardiac diagnostics

### Clause Boundary Detection

A helper function `_limit_to_clause()` splits text at connectors like `"and"`, `"but"`, `"while"`, and periods. This prevents the parser from attributing a medication to the wrong action verb when multiple actions appear in the same sentence.

---

## Limitations of Rule-Based NLP

This project intentionally uses simple techniques to demonstrate core NLP concepts. These techniques have real limitations that are important to understand:

### 1. No Negation Handling

The parser cannot distinguish between:
- *"Patient reports numbness"* (symptom **present**)
- *"Patient denies numbness"* (symptom **absent**)

Both would extract `"numbness"` as a found symptom.

### 2. Limited Vocabulary

The keyword lists are manually curated. Any symptom, medication, or test **not in the list** will be missed entirely. For example, `"neuropathic and metabolic symptoms"` requires `"neuropathic"` to be in the keyword list — the parser cannot infer meaning from word roots or context.

### 3. Brittle Pattern Matching

Regex patterns are rigid. Small variations in phrasing can cause misses:
- `"glucose of 358 mg/dL"` ✅ matches
- `"blood sugar was 358"` ❌ no match (different wording, no unit)
- `"her sugars have been running in the 300s"` ❌ no match (colloquial phrasing)

### 4. No Contextual Understanding

The parser treats each keyword match independently. It cannot:
- Determine **severity** (mild vs. severe symptoms)
- Understand **causation** (diarrhea *caused by* metformin vs. unrelated)
- Track **temporal relationships** beyond simple timeline phrases

### 5. Substring False Positives

The word `"insulin"` appears in `"endogenous insulin production"` — a phrase describing biology, not a medication. Keyword matching cannot distinguish these contexts.

---

## Future Improvements

The following enhancements would make the parser more robust. Each represents a natural next step for students who want to go deeper:

### 1. Negation Detection

Add a check for negation words (`"denies"`, `"no"`, `"without"`, `"negative for"`) appearing before a symptom keyword. Detected symptoms could be tagged as `{"symptom": "numbness", "negated": True}`.

### 2. Larger and Categorized Vocabulary

Expand keyword lists using standardized medical vocabularies (e.g., SNOMED CT, RxNorm). Organize medications by drug class to enable higher-level reasoning ("patient is on two oral agents and one insulin").

### 3. Sentence Segmentation

Split input text into individual sentences before parsing. This would improve clause boundary detection and reduce cross-sentence false positives.

### 4. Confidence Scoring

Assign a confidence score to each extraction based on how closely it matches the expected pattern. A glucose value with a unit (`mg/dL`) would score higher than a bare number near the word "glucose."

### 5. Machine Learning

A trained NLP model (e.g., spaCy's named entity recognition or a transformer-based model) could learn patterns from thousands of clinical notes, handling phrasing variations that regex cannot anticipate. This is how production clinical NLP systems work.

### 6. Structured Output Formats

Export results as FHIR-compatible resources, CSV for spreadsheet analysis, or database records for longitudinal patient tracking.

---

## For Instructors

This project is designed for an **introductory NLP or Python programming class**. It covers:

| Concept | Where It Appears |
|---|---|
| Functions with parameters and return values | Every `extract_*()` function in `parser.py` |
| Dictionaries as structured data | Return values of `parse_clinical_text()` |
| Lists and iteration | Keyword lists, `for` loops over matches |
| Regular expressions | `extract_glucose()`, `extract_a1c()`, `extract_dose_changes()` |
| String methods | `.lower()`, `.strip()`, `.split()`, `in` operator |
| Modular code organization | Separate files for parser, data, and application logic |

### Discussion Prompts

1. **Negation:** How would you modify `extract_symptoms()` to handle *"patient denies blurred vision"*?
2. **Ambiguity:** The word *"insulin"* appears in *"endogenous insulin production"* — how could the parser avoid flagging this as a medication?
3. **Coverage vs. precision:** Adding more keywords increases recall but may introduce false positives. How would you measure this tradeoff?
4. **Scalability:** What happens when the vocabulary lists grow to thousands of entries? What data structures would be more efficient than Python lists?
5. **ML comparison:** What advantages would a machine learning model have over this rule-based approach? What disadvantages?

### Suggested Extensions

- Add a `negation.py` module that checks for negation words before symptom matches
- Have students add 5 new clinical sentences and measure which ones parse correctly
- Compare the structured output of two different clinical notes about the same patient
- Export to CSV and visualize A1C trends over time with matplotlib

---

## License

This project is provided for educational purposes. Feel free to modify and distribute.
