import csv
import os
import difflib


def load_slang_dictionary(csv_path: str) -> dict:
    """
    Load the slang -> standard English dictionary from a CSV file.

    The CSV is expected to have two columns with header:
        slang,standard
    """
    slang_to_standard = {}

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found at: {csv_path}")

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            slang = str(row["slang"]).strip().lower()
            standard = str(row["standard"]).strip()
            # keep first value if duplicates appear
            if slang and slang not in slang_to_standard:
                slang_to_standard[slang] = standard

    return slang_to_standard


class GenZSlangExplainer:
    """
    Simple dictionary-based GenZ slang -> Standard English explainer.

    Usage:
        explainer = GenZSlangExplainer("data/genz_slang_520.csv")
        explainer.explain("no cap")
    """

    def __init__(self, csv_path: str = "data/genz_slang_520.csv"):
        self.csv_path = csv_path
        self.slang_dict = load_slang_dictionary(csv_path)

    def explain(self, slang: str) -> str:
        """
        Return a Standard English explanation for the given slang string.

        1. Exact match (case-insensitive).
        2. If not found, try fuzzy matching and suggest the closest slang.
        3. If still not found, return an 'unknown slang' message.
        """
        if not slang or not slang.strip():
            return "Please enter a slang word or phrase."

        key = slang.strip().lower()

        # 1) Exact match
        if key in self.slang_dict:
            return self.slang_dict[key]

        # 2) Fuzzy match
        candidates = difflib.get_close_matches(
            key, self.slang_dict.keys(), n=1, cutoff=0.7
        )
        if candidates:
            best = candidates[0]
            return (
                f"I didn't find '{slang}'. Did you mean '{best}'? "
                f"Meaning: {self.slang_dict[best]}"
            )

        # 3) Unknown slang
        return f"Sorry, I don't know the slang '{slang}'. You can add it to the dataset."


def main():
    """
    Command-line interface.

    Run with:
        python src/slang_explainer.py
    and then type slang words interactively.
    """
    csv_path = os.environ.get("SLANG_CSV", "data/genz_slang_520.csv")
    explainer = GenZSlangExplainer(csv_path)

    print("GenZ Slang → Standard English Explainer")
    print(f"(loading dictionary from: {csv_path})")
    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        try:
            slang = input("Enter a GenZ slang word/phrase: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if slang.lower() in {"quit", "exit"}:
            print("Goodbye!")
            break

        meaning = explainer.explain(slang)
        print("Meaning:", meaning)
        print()


if __name__ == "__main__":
    main()