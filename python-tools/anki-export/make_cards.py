#!/usr/bin/env python3
"""Collect '## Flashcards' sections from my write-ups and notes
and write one tab-separated file that Anki can import."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = [ROOT / "writeups", ROOT / "notes"]
OUTPUT = Path(__file__).resolve().parent / "anki-cards.tsv"
MAX_LEN = 300


def clean(text):
    return " ".join(text.split())


def extract_cards(text):
    cards = []
    in_section = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            in_section = stripped.lstrip("#").strip().lower() == "flashcards"
            continue
        if in_section and "::" in stripped:
            stripped = stripped.lstrip("-* ").strip()
            front, _, back = stripped.partition("::")
            front, back = clean(front), clean(back)
            if front and back and len(front) <= MAX_LEN and len(back) <= MAX_LEN:
                cards.append((front, back))
    return cards


def main():
    rows = []
    for folder in SOURCES:
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.md")):
            cards = extract_cards(path.read_text(encoding="utf-8"))
            tag = path.stem.replace(" ", "-")
            for front, back in cards:
                rows.append((front, back, tag))
            print(f"{path.name}: {len(cards)} cards")

    with OUTPUT.open("w", encoding="utf 8") as f:
        f.write("#separator:tab\n#html:false\n#tags column:3\n")
        for front, back, tag in rows:
            f.write(f"{front}\t{back}\t{tag}\n")

    print(f"\nWrote {len(rows)} cards to {OUTPUT}")


if __name__ == "__main__":
    main()
