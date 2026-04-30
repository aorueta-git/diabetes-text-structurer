"""
app.py — Diabetes Text Structurer  (main entry point)
======================================================

Run this file to see the NLP parser in action:

    python app.py

It will:
    1. Load 10 sample clinical sentences from sample_texts.py
    2. Parse each sentence with parser.py
    3. Print a neatly formatted report to the terminal

No databases, no APIs, no machine learning — just Python, regex,
and keyword matching.
"""

# ── Imports ─────────────────────────────────────────────────────────
# We import our own modules (parser + sample data) and one stdlib
# module for pretty‑printing dictionaries.
from parser import parse_clinical_text    # our main parse function
from sample_texts import SAMPLE_TEXTS     # list of 10 sample sentences
import json                               # for pretty‑printing dicts


# ====================================================================
# Helper: pretty‑print a single parsed result
# ====================================================================

def print_section(label: str, data, indent: int = 4):
    """
    Print one section of the parsed output with a label.

    Parameters
    ----------
    label  : str   — section heading  (e.g. "Glucose Values")
    data   : any   — the extracted data (list, dict, str, etc.)
    indent : int   — spaces to indent sub‑items
    """
    prefix = " " * indent  # indentation string

    # If the data is empty, say so and return early.
    if not data:
        print(f"{prefix}{label}: (none found)")
        return

    # ── Lists of dicts (glucose, a1c, medications, dose_changes, test_results)
    if isinstance(data, list) and data and isinstance(data[0], dict):
        print(f"{prefix}{label}:")
        for item in data:
            # Build a compact one‑line summary of the dict
            parts = [f"{k}: {v}" for k, v in item.items()]
            print(f"{prefix}    • {' | '.join(parts)}")

    # ── Plain lists of strings (symptoms, started, stopped, tests, timeline)
    elif isinstance(data, list):
        print(f"{prefix}{label}: {', '.join(str(v) for v in data)}")

    # ── Scalar value (shouldn't happen often, but just in case)
    else:
        print(f"{prefix}{label}: {data}")


def display_result(index: int, result: dict):
    """
    Display the full parsed result for one clinical sentence.

    Parameters
    ----------
    index  : int  — 1‑based sentence number
    result : dict — output from parse_clinical_text()
    """
    width = 70  # visual separator width

    print()
    print("=" * width)
    print(f"  SAMPLE {index}")
    print("=" * width)

    # Show the original text, word‑wrapped inside quotes.
    print(f'    Text: "{result["original_text"]}"')
    print("-" * width)

    # Print each extracted category.
    print_section("Glucose Values",       result["glucose"])
    print_section("A1C Values",           result["a1c"])
    print_section("Symptoms",             result["symptoms"])
    print_section("Medications",          result["medications"])
    print_section("Medication Started",   result["medication_started"])
    print_section("Medication Stopped",   result["medication_stopped"])
    print_section("Dose Changes",         result["dose_changes"])
    print_section("Medical Tests",        result["medical_tests"])
    print_section("Test Results",         result["test_results"])
    print_section("Timeline References",  result["timeline"])

    print("-" * width)


# ====================================================================
# Interactive mode: let the user type their own text
# ====================================================================

def interactive_mode():
    """
    Let the user type (or paste) their own clinical text and see
    the structured output.  Type 'quit' or 'exit' to stop.
    """
    print()
    print("=" * 70)
    print("  INTERACTIVE MODE")
    print("  Type a clinical sentence and press Enter to parse it.")
    print("  Type 'quit' or 'exit' to return to the menu.")
    print("=" * 70)

    while True:
        print()
        try:
            user_input = input("Enter text → ").strip()
        except (EOFError, KeyboardInterrupt):
            # Handle Ctrl‑D / Ctrl‑C gracefully.
            print("\n  Exiting interactive mode.")
            break

        if user_input.lower() in ("quit", "exit", "q"):
            print("  Exiting interactive mode.")
            break

        if not user_input:
            print("  (empty input — try again)")
            continue

        # Parse and display
        result = parse_clinical_text(user_input)
        display_result("USER", result)


# ====================================================================
# Export: dump all parsed results as JSON
# ====================================================================

def export_json():
    """
    Parse all sample texts and write the structured output to a
    JSON file called 'output.json'.
    """
    all_results = []
    for text in SAMPLE_TEXTS:
        all_results.append(parse_clinical_text(text))

    filename = "output.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)

    print(f"\n  ✅ Exported {len(all_results)} parsed results to '{filename}'.")


# ====================================================================
# Main menu
# ====================================================================

def main():
    """
    Main entry point.  Shows a simple text menu with three options:

        1. Parse and display all 10 sample sentences.
        2. Enter interactive mode (type your own text).
        3. Export all results to JSON.
    """
    banner = r"""
    ╔══════════════════════════════════════════════════════════════╗
    ║          🩺  DIABETES TEXT STRUCTURER  🩺                   ║
    ║   Parse clinical narratives into structured Python dicts    ║
    ║                                                              ║
    ║   Techniques: regex · keyword matching · dictionaries        ║
    ║   No ML · No APIs · No databases — just Python!              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

    while True:
        print("\n  MENU")
        print("  ─────────────────────────────────────")
        print("  [1] Parse all 10 sample sentences")
        print("  [2] Interactive mode (type your own)")
        print("  [3] Export results to JSON")
        print("  [4] Quit")
        print()

        try:
            choice = input("  Choose an option (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Goodbye!")
            break

        if choice == "1":
            # ── Parse every sample sentence and display results ──
            print(f"\n  Parsing {len(SAMPLE_TEXTS)} sample texts...\n")
            for i, text in enumerate(SAMPLE_TEXTS, start=1):
                result = parse_clinical_text(text)
                display_result(i, result)

        elif choice == "2":
            interactive_mode()

        elif choice == "3":
            export_json()

        elif choice == "4":
            print("\n  Goodbye!")
            break

        else:
            print("  ⚠ Invalid choice.  Please enter 1, 2, 3, or 4.")


# ── Run the program ─────────────────────────────────────────────────
if __name__ == "__main__":
    main()
