from pathlib import Path
import csv
import re

CHAPTERS_DIR = Path("cards")
OUTPUT_DIR = Path(".")
OUTPUT_DIR.mkdir(exist_ok=True)

cards = []
seen_ids = set()

def get_field(block, field):
    pattern = rf"<{field}>(.*?)</{field}>"
    match = re.search(pattern, block, re.DOTALL)

    return match.group(1).strip() if match else ""

for file in sorted(CHAPTERS_DIR.glob("*.html")):

    if file.stem == "NewChapter":
        continue

    # Extract book and chapter from filename
    book, chapter = file.stem.rsplit("_", 1)

    html = file.read_text(encoding="utf-8")

    # Remove HTML comments
    html = re.sub(r"<!--.*?-->", "", html, flags=re.DOTALL)

    # Find cards
    card_blocks = re.findall(
        r"<card\b([^>]*)>(.*?)</card>",
        html,
        re.DOTALL
    )

    for card_number, (attributes, block) in enumerate(card_blocks, start=1):

        id_match = re.search(r'\bid="([^"]*)"', attributes)
        card_id = id_match.group(1) if id_match else ""

        location = f"{file} (card #{card_number})"

        if not card_id:
            raise ValueError(f"Missing ID: {location}")

        if card_id in seen_ids:
            raise ValueError(
                f"Duplicate ID: '{card_id}'\n"
                f"First found: {seen_ids[card_id]}\n"
                f"Found again: {location}"
            )

        seen_ids.add(card_id)

        figure = get_field(block, "figure")

        if figure:
            figure = f'<img src="{figure}">'

        cards.append([
            card_id,
            get_field(block, "front"),
            get_field(block, "answer"),
            book,
            chapter,
            figure,
            get_field(block, "tags")
        ])

output_file = OUTPUT_DIR / "anki_import.tsv"

with output_file.open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f, delimiter="\t")
    writer.writerows(cards)

print(f"Exported {len(cards)} cards!")
print(f"Output: {output_file}")