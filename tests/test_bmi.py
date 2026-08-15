import pytest

from app.bmi import calculate_bmi


def test_calculate_bmi_returns_expected_value():
    assert calculate_bmi(70, 1.75) == 22.86


def test_calculate_bmi_rounds_to_two_decimal_places():
    assert calculate_bmi(68, 1.7) == 23.53


@pytest.mark.parametrize(
    ("weight_kg", "height_m"),
    [
        (0, 1.75),
        (-10, 1.75),
    ],
)
def test_calculate_bmi_rejects_invalid_weight(weight_kg, height_m):
    with pytest.raises(ValueError, match="weight_kg must be greater than zero"):
        calculate_bmi(weight_kg, height_m)


@pytest.mark.parametrize(
    ("weight_kg", "height_m"),
    [
        (70, 0),
        (70, -1.5),
    ],
)
def test_calculate_bmi_rejects_invalid_height(weight_kg, height_m):
    with pytest.raises(ValueError, match="height_m must be greater than zero"):
        calculate_bmi(weight_kg, height_m)
