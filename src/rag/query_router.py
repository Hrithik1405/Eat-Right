
from src.ingestion.menu_parser import get_highest_protein_items
import re


def route_query(question):

    question = question.lower()

    # High protein with calorie constraint
    has_protein_query = any(keyword in question for keyword in [
        "highest protein",
        "most protein",
        "high protein",
        "protein-rich",
        "protein rich"
    ])

    has_calorie_limit = bool(
        re.search(
            r"(below|under|less than|maximum|max)\s+\d+\s*(kcal|calories)?",
            question
        )
    )

    if has_protein_query and has_calorie_limit:
        return "highest_protein_under_calories"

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

    # Apply category filter
    filtered_items = [
        item for item in menu_items
        if category is None or item["category"] == category
    ]

    # Highest protein under a calorie limit
    if query_type == "highest_protein_under_calories":

        match = re.search(
            r"(?:below|under|less than|maximum|max)\s+(\d+)",
            question
        )

        calorie_limit = int(match.group(1))

        matching_items = [
            item for item in filtered_items
            if item["calories"] < calorie_limit
        ]

        if matching_items:

            highest_protein = max(
                item["protein"] for item in matching_items
            )

            results = [
                item for item in matching_items
                if item["protein"] == highest_protein
            ]

            return (
                f"Here are the highest-protein dish(es) below "
                f"{calorie_limit} kcal:\n"
                + "\n".join(
                    f"{item['name']} — {item['protein']}g protein, "
                    f"{item['calories']} kcal"
                    for item in results
                )
            )

        # No dish meets the calorie requirement.
        if not filtered_items:
            return "I couldn't find any matching dishes in that category."

        closest_match = max(
            filtered_items,
            key=lambda item: item["protein"]
        )

        return (
            f"I couldn't find a dish with high protein below "
            f"{calorie_limit} kcal on our current menu.\n\n"
            f"Our highest-protein option is {closest_match['name']} "
            f"with {closest_match['protein']}g protein "
            f"and {closest_match['calories']} kcal, "
            f"which exceeds your calorie limit."
        )

    # Highest protein
    if query_type == "highest_protein":

        results = get_highest_protein_items(filtered_items)

        if not results:
            return "I couldn't find matching dishes on our current menu."

        return "\n".join(
            f"{item['name']} — {item['protein']}g protein"
            for item in results
        )

    # Lowest calories
    if query_type == "lowest_calories":

        if not filtered_items:
            return "I couldn't find matching dishes on our current menu."

        result = min(
            filtered_items,
            key=lambda item: item["calories"]
        )

        return f"{result['name']} — {result['calories']} kcal"

    # Cheapest
    if query_type == "cheapest":

        if not filtered_items:
            return "I couldn't find matching dishes on our current menu."

        result = min(
            filtered_items,
            key=lambda item: item["price"]
        )

        return f"{result['name']} — ₹{result['price']}"

    # Most expensive
    if query_type == "most_expensive":

        if not filtered_items:
            return "I couldn't find matching dishes on our current menu."

        result = max(
            filtered_items,
            key=lambda item: item["price"]
        )

        return f"{result['name']} — ₹{result['price']}"

    return None



def check_menu_availability(question, menu_items):
    """
    Returns:
        True  -> Food/ingredient found
        False -> Food/ingredient not found
        None  -> Not an availability question
    """

    question = question.lower().strip()

    availability_pattern = (
        r"\b(contain|contains|include|includes|serve|serves|"
        r"offer|offers|sell|sells|carry|carries)\b"
        r"|\b(do you have|does the menu have)\b"
        r"|\b(is there|are there)\b"
        r"|\b(is|are)\s+.+\s+available\b"
        r"|\b.+\s+available\??$"
    )

    if not re.search(availability_pattern, question):
        return None

    ignored_words = {
        "does", "do", "you", "the", "menu",
        "contain", "contains", "include", "includes",
        "serve", "serves", "offer", "offers",
        "sell", "sells", "carry", "carries",
        "have", "has", "is", "are", "there",
        "any", "food", "foods", "dish", "dishes",
        "item", "items", "restaurant", "currently",
        "available", "with", "in", "on", "a", "an",
        "it", "something", "anything"
    }

    requested_terms = [
        word
        for word in re.findall(r"\b[a-z]+\b", question)
        if word not in ignored_words
    ]

    if not requested_terms:
        return None

    menu_text = " ".join(
        f"{item['name']} {item.get('description', '')}"
        for item in menu_items
    ).lower()

    menu_words = set(re.findall(r"\b[a-z]+\b", menu_text))

    return all(term in menu_words for term in requested_terms)

