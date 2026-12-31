REQUIRED_FIELDS = [
    "id",
    "name",
    "category",
    "calories",
    "protein",
    "carbs",
    "fat",
    "price"
]


def validate_menu_items(items):

    errors = []

    # Check total number of extracted items
    if len(items) != 18:
        errors.append(
            f"Expected 18 menu items, found {len(items)}"
        )

    # Check every extracted item
    for item in items:

        for field in REQUIRED_FIELDS:

            if field not in item or item[field] is None:
                errors.append(
                    f"Item {item.get('id')}: missing {field}"
                )

        if item.get("category") not in [
            "VEG", "EGG", "NON-VEG"
        ]:
            errors.append(
                f"Item {item.get('id')}: invalid category"
            )

    return errors