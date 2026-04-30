"""
sample_texts.py — 10 Anonymized Sample Diabetes Clinical Sentences
===================================================================

These sentences mimic real diabetes clinical notes but contain NO real
patient data.  Each sentence is designed to exercise one or more of the
extraction capabilities built into parser.py:

    • glucose / A1C values
    • symptoms
    • medications (started, stopped, dose changes)
    • medical tests and results
    • timeline references

The list is intentionally varied so beginners can see how the same
parser handles different phrasing styles.
"""

# ---------------------------------------------------------------------------
# Each entry is a plain Python string.  We store them in a list so the
# main app can iterate over them easily.
# ---------------------------------------------------------------------------

SAMPLE_TEXTS = [
    # 1 — acute presentation with very high glucose + A1C
    "Lean athletic patient with lifelong near-daily exercise presented "
    "after prolonged vomiting with random glucose of 358 mg/dL and A1C "
    "of 12.96%.",

    # 2 — multiple symptoms before diagnosis
    "Patient reported years of increased thirst, frequent urination, "
    "progressive unexplained weight loss, and numbness in the feet "
    "before diagnosis.",

    # 3 — autoimmune panel + C-peptide lab results
    "Autoimmune antibody panel was negative and C-peptide measured 5.3 "
    "after breakfast, suggesting preserved endogenous insulin production.",

    # 4 — insulin initiation after consultation
    "Started rapid-acting insulin with meal-based dose adjustment and "
    "basal insulin at night after endocrinology consultation.",

    # 5 — medication intolerance
    "Metformin was initially not tolerated because of severe diarrhea "
    "and treatment was adjusted.",

    # 6 — A1C improvement over time
    "A1C improved from 12.96% at diagnosis to 8.8% within weeks and "
    "later decreased to 6.8%.",

    # 7 — medication transition (stop rapid insulin, start combo therapy)
    "Rapid insulin was discontinued. Patient started sitagliptin-"
    "metformin combination therapy twice daily while continuing basal "
    "insulin.",

    # 8 — cardiac symptoms despite improved glucose
    "Patient developed nighttime palpitations, chest discomfort, and "
    "tingling sensations despite improved glucose control.",

    # 9 — cardiac workup with mixed results
    "Stress test and Holter monitor were normal, but coronary CT later "
    "showed mild coronary plaque in one vessel.",

    # 10 — summary of atypical presentation
    "Despite lean phenotype and regular exercise, patient developed "
    "severe hyperglycemia with neuropathic and metabolic symptoms.",
]
