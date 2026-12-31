
from src.ingestion.menu_parser import get_highest_protein_items


def route_query(question):

    question = question.lower()

    if any(keyword in question for keyword in [
        "highest protein",
        "most protein"
    ]):
        return "highest_protein"

    if any(keyword in question for keyword in [
        "lowest calories",
        "least calories"
    ]):
        return "lowest_calories"

    if "cheapest" in question:
        return "cheapest"

    if "most expensive" in question:
        return "most_expensive"

    return "rag"


def handle_structured_query(question, menu_items):

    question = question.lower()
    query_type = route_query(question)

    # Identify category filters
    category = None

    if "vegetarian" in question or "veg " in question:
        category = "VEG"

    elif "non-vegetarian" in question or "non veg" in question:
        category = "NON-VEG"

    elif "egg" in question:
        category = "EGG"

    # Highest protein
    if query_type == "highest_protein":

        filtered_items = [
            item for item in menu_items
            if category is None or item["category"] == category
        ]

        results = get_highest_protein_items(
            filtered_items
        )

        if not results:
            return "No matching menu items found."

        return "\n".join(
            f"{item['name']} — {item['protein']}g protein"
            for item in results
        )

    # Lowest calories
    if query_type == "lowest_calories":

        filtered_items = [
            item for item in menu_items
            if category is None or item["category"] == category
        ]

        if not filtered_items:
            return "No matching menu items found."

        result = min(
            filtered_items,
            key=lambda item: item["calories"]
        )

        return f"{result['name']} — {result['calories']} kcal"

    # Cheapest
    if query_type == "cheapest":

        filtered_items = [
            item for item in menu_items
            if category is None or item["category"] == category
        ]

        if not filtered_items:
            return "No matching menu items found."

        result = min(
            filtered_items,
            key=lambda item: item["price"]
        )

        return f"{result['name']} — ₹{result['price']}"

    # Most expensive
    if query_type == "most_expensive":

        filtered_items = [
            item for item in menu_items
            if category is None or item["category"] == category
        ]

        if not filtered_items:
            return "No matching menu items found."

        result = max(
            filtered_items,
            key=lambda item: item["price"]
        )

        return f"{result['name']} — ₹{result['price']}"

    return None
