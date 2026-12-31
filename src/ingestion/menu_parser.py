
import re


def extract_menu_items(documents):

    items = []
    current_item = None

    item_pattern = re.compile(
        r"^(\d{2})\s+(.+?)\s+\[(VEG|EGG|NON-VEG)\]$"
    )

    nutrition_pattern = re.compile(
        r"(\d+)\s*kcal\s*[•·]\s*P\s*(\d+)g"
        r"\s*[·•]\s*C\s*(\d+)g"
        r"\s*[·•]\s*F\s*(\d+)g"
    )

    price_pattern = re.compile(r"₹\s*(\d+)")

    for document in documents:

        for line in document.page_content.splitlines():

            line = line.strip()

            # Detect a new numbered menu item
            match = item_pattern.match(line)

            if match:

                current_item = {
                    "id": int(match.group(1)),
                    "name": match.group(2).strip(),
                    "category": match.group(3),
                    "description": "",
                    "calories": None,
                    "protein": None,
                    "carbs": None,
                    "fat": None,
                    "price": None
                }

                items.append(current_item)
                continue

            if current_item is None:
                continue

            # Extract nutritional values
            nutrition_match = nutrition_pattern.search(line)

            if nutrition_match:

                current_item["calories"] = int(
                    nutrition_match.group(1)
                )
                current_item["protein"] = int(
                    nutrition_match.group(2)
                )
                current_item["carbs"] = int(
                    nutrition_match.group(3)
                )
                current_item["fat"] = int(
                    nutrition_match.group(4)
                )

                continue

            # Extract price
            price_match = price_pattern.search(line)

            if price_match and current_item["price"] is None:

                current_item["price"] = int(
                    price_match.group(1)
                )

                continue

            # Collect description
            if (
                line
                and not line.startswith("EAT RIGHT")
                and not line.isdigit()
            ):

                current_item["description"] += line + " "

    return items

def get_highest_protein_items(items, category=None):

    filtered_items = [
        item for item in items
        if item["protein"] is not None
        and (category is None or item["category"] == category)
    ]

    if not filtered_items:
        return []

    max_protein = max(
        item["protein"]
        for item in filtered_items
    )

    return [
        item for item in filtered_items
        if item["protein"] == max_protein
    ]
