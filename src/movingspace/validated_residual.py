"""Exact-rational a posteriori bounds for binary floating-point matrix inputs.

The certificate treats each supplied IEEE-754 value as its exact binary rational.
It therefore certifies the finite-dimensional algebraic problem defined by those
frozen inputs. It does not enclose errors made earlier while assembling geometry,
material data, stiffness matrices, or their parameter derivatives.
"""

from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from math import isqrt

ScalarMatrix = Sequence[Sequence[float]]
ScalarVector = Sequence[float]


def _fraction(value: float) -> Fraction:
    return Fraction.from_float(float(value))


def _matrix(values: ScalarMatrix) -> list[list[Fraction]]:
    return [[_fraction(value) for value in row] for row in values]


def _vector(values: ScalarVector) -> list[Fraction]:
    return [_fraction(value) for value in values]


def _transpose(matrix: list[list[Fraction]]) -> list[list[Fraction]]:
    return [list(column) for column in zip(*matrix, strict=True)]


def _matmul(
    left: list[list[Fraction]], right: list[list[Fraction]]
) -> list[list[Fraction]]:
    columns = _transpose(right)
    return [
        [sum((a * b for a, b in zip(row, column, strict=True)), Fraction()) for column in columns]
        for row in left
    ]


def _matvec(matrix: list[list[Fraction]], vector: list[Fraction]) -> list[Fraction]:
    return [
        sum((a * b for a, b in zip(row, vector, strict=True)), Fraction())
        for row in matrix
    ]


def _inverse(matrix: list[list[Fraction]]) -> list[list[Fraction]]:
    size = len(matrix)
    augmented = [
        row[:] + [Fraction(int(i == j)) for j in range(size)]
        for i, row in enumerate(matrix)
    ]
    for column in range(size):
        pivot = next(
            (row for row in range(column, size) if augmented[row][column] != 0),
            None,
        )
        if pivot is None:
            raise ValueError("matrix is singular")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        scale = augmented[column][column]
        augmented[column] = [value / scale for value in augmented[column]]
        for row in range(size):
            if row == column:
                continue
            factor = augmented[row][column]
            if factor:
                augmented[row] = [
                    value - factor * pivot_value
                    for value, pivot_value in zip(
                        augmented[row], augmented[column], strict=True
                    )
                ]
    return [row[size:] for row in augmented]


def _assert_symmetric_positive_definite(matrix: list[list[Fraction]]) -> None:
    size = len(matrix)
    if any(matrix[i][j] != matrix[j][i] for i in range(size) for j in range(size)):
        raise ValueError("matrix must be exactly symmetric")
    lower = [[Fraction() for _ in range(size)] for _ in range(size)]
    diagonal = [Fraction() for _ in range(size)]
    for i in range(size):
        lower[i][i] = Fraction(1)
        for j in range(i):
            value = matrix[i][j] - sum(
                (
                    lower[i][k] * lower[j][k] * diagonal[k]
                    for k in range(j)
                ),
                Fraction(),
            )
            lower[i][j] = value / diagonal[j]
        pivot = matrix[i][i] - sum(
            (lower[i][k] ** 2 * diagonal[k] for k in range(i)),
            Fraction(),
        )
        if pivot <= 0:
            raise ValueError("matrix is not positive definite")
        diagonal[i] = pivot


def _sqrt_upper(value: Fraction, bits: int = 80) -> Fraction:
    """Return a rational upper bound for sqrt(value), using integer arithmetic."""
    if value < 0:
        raise ValueError("square-root argument must be nonnegative")
    if value == 0:
        return Fraction()
    scale = 1 << bits
    scaled_ceiling = (
        value.numerator * scale * scale + value.denominator - 1
    ) // value.denominator
    root = isqrt(scaled_ceiling)
    if root * root < scaled_ceiling:
        root += 1
    return Fraction(root, scale)


def _dual_norm_squared(
    residual: list[Fraction], inverse: list[list[Fraction]]
) -> Fraction:
    return sum(
        (
            residual[i] * inverse[i][j] * residual[j]
            for i in range(len(residual))
            for j in range(len(residual))
        ),
        Fraction(),
    )


def certify_sensitivity_residual(
    stiffness: ScalarMatrix,
    stiffness_derivative: ScalarMatrix,
    load: ScalarVector,
    load_derivative: ScalarVector,
    discrete_state: ScalarVector,
    discrete_sensitivity: ScalarVector,
) -> dict[str, Fraction]:
    """Return exact-rational upper bounds for a frozen finite-dimensional model.

    The input floats are interpreted as exact binary rationals. The returned
    sensitivity_bound satisfies the residual theorem for that exact rational
    matrix problem, provided the supplied matrix represents the intended
    discrete operator and its derivative.
    """
    a = _matrix(stiffness)
    a_dot = _matrix(stiffness_derivative)
    f = _vector(load)
    f_dot = _vector(load_derivative)
    x_h = _vector(discrete_state)
    x_h_dot = _vector(discrete_sensitivity)
    _assert_symmetric_positive_definite(a)
    a_inverse = _inverse(a)

    r0 = [
        f_i - ax_i
        for f_i, ax_i in zip(f, _matvec(a, x_h), strict=True)
    ]
    a_dot_xh = _matvec(a_dot, x_h)
    a_xh_dot = _matvec(a, x_h_dot)
    r1 = [
        f_dot_i - ad_i - axd_i
        for f_dot_i, ad_i, axd_i in zip(
            f_dot, a_dot_xh, a_xh_dot, strict=True
        )
    ]

    primal_dual_squared = _dual_norm_squared(r0, a_inverse)
    sensitivity_dual_squared = _dual_norm_squared(r1, a_inverse)
    inverse_infinity_norm = max(
        sum((abs(value) for value in row), Fraction()) for row in a_inverse
    )
    derivative_frobenius_squared = sum(
        (value * value for row in a_dot for value in row), Fraction()
    )
    derivative_frobenius_upper = _sqrt_upper(derivative_frobenius_squared)
    operator_factor_upper = inverse_infinity_norm * derivative_frobenius_upper
    primal_dual_upper = _sqrt_upper(primal_dual_squared)
    sensitivity_dual_upper = _sqrt_upper(sensitivity_dual_squared)
    sensitivity_bound = (
        sensitivity_dual_upper + operator_factor_upper * primal_dual_upper
    )
    return {
        "primal_dual_squared": primal_dual_squared,
        "primal_dual_upper": primal_dual_upper,
        "sensitivity_dual_squared": sensitivity_dual_squared,
        "sensitivity_dual_upper": sensitivity_dual_upper,
        "inverse_infinity_norm": inverse_infinity_norm,
        "derivative_frobenius_upper": derivative_frobenius_upper,
        "operator_factor_upper": operator_factor_upper,
        "sensitivity_bound": sensitivity_bound,
    }
