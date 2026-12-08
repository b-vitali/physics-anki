
from pathlib import Path
import csv
import re
from collections import defaultdict

CHAPTERS_DIR = Path("cards")
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Book IDs to skip (based on the filename prefix)
SKIP_BOOKS = {
    "Thompson",
}

cards_by_book = defaultdict(list)
seen_ids = {}

def get_field(block, field):
    pattern = rf"<{field}>(.*?)</{field}>"
    match = re.search(pattern, block, re.DOTALL)
    return match.group(1).strip() if match else ""

for file in sorted(CHAPTERS_DIR.rglob("*.html")):
    if file.stem == "NewChapter":
        continue

    # Extract book and chapter from filename
    book, chapter = file.stem.rsplit("_", 1)

    # Skip selected books
    if book in SKIP_BOOKS:
        continue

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

        seen_ids[card_id] = location

        figure = get_field(block, "figure")

        if figure:
            figure = f'<img src="{figure}">'

        cards_by_book[book].append([
            card_id,
            get_field(block, "front"),
            get_field(block, "answer"),
            book,
            chapter,
            figure,
            get_field(block, "tags")
        ])

# Export one TSV per book
total = 0

for book, cards in sorted(cards_by_book.items()):

    # Sort numerically by custom ID
    cards.sort(key=lambda card: int(card[0]))

    output_file = OUTPUT_DIR / f"{book}.tsv"

    with output_file.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerows(cards)

    print(f"{book}: {len(cards)} cards -> {output_file}")
    total += len(cards)

print(f"\nExported {total} cards across {len(cards_by_book)} books!")