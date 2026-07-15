import pytest

from stateless_server.tools.calculator import CalculationError, calculate


def test_calculate_addition():
    assert calculate("2 + 3") == 5


def test_calculate_operator_precedence():
    assert calculate("2 + 3 * 4") == 14


def test_calculate_parentheses():
    assert calculate("(2 + 3) * 4") == 20


def test_calculate_negative_numbers():
    assert calculate("-5 + 10") == 5


def test_calculate_division_by_zero_raises():
    with pytest.raises(CalculationError, match="division by zero"):
        calculate("1 / 0")


def test_calculate_malformed_expression_raises():
    with pytest.raises(CalculationError):
        calculate("2 +")


def test_calculate_rejects_non_arithmetic():
    with pytest.raises(CalculationError):
        calculate("__import__('os').system('echo hi')")
