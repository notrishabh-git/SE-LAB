"""Validated parsers and calculations for recycling reward inputs."""

import math


def parse_collection(text):
    """Parse 'material:kg'; return (title-cased material, weight) or None."""
    if not isinstance(text, str) or text.count(":") != 1:
        return None
    material, kg = (part.strip() for part in text.split(":", 1))
    if not material or not kg:
        return None
    try:
        weight = float(kg)
    except ValueError:
        return None
    if not math.isfinite(weight) or weight < 0:
        return None
    return material.title(), weight


def weight_average(weights_csv):
    """Return the floor average of nonnegative integer weights, or None."""
    if not isinstance(weights_csv, str) or not weights_csv.strip():
        return None
    tokens = weights_csv.split(",")
    if any(not token.strip() for token in tokens):
        return None
    try:
        values = [int(token.strip()) for token in tokens]
    except ValueError:
        return None
    if any(value < 0 for value in values):
        return None
    return sum(values) // len(values)


def net_points(text):
    """Calculate points * 2 - penalty; invalid or non-finite inputs -> None."""
    if not isinstance(text, str) or text.count("|") != 1:
        return None
    points_text, penalty_text = (part.strip() for part in text.split("|", 1))
    if not points_text or not penalty_text:
        return None
    try:
        points, penalty = float(points_text), float(penalty_text)
    except ValueError:
        return None
    if not all(math.isfinite(value) for value in (points, penalty)):
        return None
    if points < 0 or penalty < 0:
        return None
    return max(points * 2 - penalty, 0)


def main():
    print("==== Running parse_collection ====")
    user_input = input("Enter material:weight in kg (e.g. paper:12): ")
    print("Material and Weight:", parse_collection(user_input))

    print("\n==== Running weight_average ====")
    user_input = input("Enter weights in kg as CSV (e.g. 5,12,20): ")
    print("Average Weight:", weight_average(user_input))

    print("\n==== Running net_points ====")
    user_input = input("Enter points|penalty (e.g. 80|10): ")
    print("Net Points:", net_points(user_input))


if __name__ == "__main__":
    main()
