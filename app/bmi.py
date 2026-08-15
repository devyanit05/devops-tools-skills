def calculate_bmi(weight_kg: float, height_m: float) -> float:
    """Return BMI from weight in kilograms and height in meters."""
    if weight_kg <= 0:
        raise ValueError("weight_kg must be greater than zero")
    if height_m <= 0:
        raise ValueError("height_m must be greater than zero")

    return round(weight_kg / (height_m ** 2), 2)
