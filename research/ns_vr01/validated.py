"""Rational interval evaluation for the NS-VR-01A closed-form certificate.

All endpoints are fractions. Pi is enclosed with Machin's identity and
alternating arctangent series. exp(-x), 0 <= x <= 4, is enclosed by squaring
a rational enclosure of exp(-x/2), whose alternating Taylor tail decreases
for the chosen truncation order (terms >= 1, x/2 <= 2).

This validates closed-form benchmark arithmetic only, not arbitrary solver data.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from math import factorial


@dataclass(frozen=True)
class Interval:
    lo: F
    hi: F

    def __post_init__(self):
        if self.lo > self.hi:
            raise ValueError("invalid interval")

    @staticmethod
    def point(x):
        q = x if isinstance(x, F) else F(x)
        return Interval(q, q)

    def __add__(self, other):
        other = as_interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-as_interval(other))

    def __rsub__(self, other):
        return as_interval(other) - self

    def __mul__(self, other):
        other = as_interval(other)
        vals = (self.lo*other.lo, self.lo*other.hi,
                self.hi*other.lo, self.hi*other.hi)
        return Interval(min(vals), max(vals))

    __rmul__ = __mul__

    def reciprocal(self):
        if self.lo <= 0 <= self.hi:
            raise ZeroDivisionError("interval contains zero")
        return Interval(1/self.hi, 1/self.lo)

    def __truediv__(self, other):
        return self * as_interval(other).reciprocal()

    def __rtruediv__(self, other):
        return as_interval(other) / self

    def square(self):
        if self.lo >= 0:
            return Interval(self.lo*self.lo, self.hi*self.hi)
        if self.hi <= 0:
            return Interval(self.hi*self.hi, self.lo*self.lo)
        return Interval(F(0), max(self.lo*self.lo, self.hi*self.hi))


def as_interval(x):
    return x if isinstance(x, Interval) else Interval.point(x)


def atan_reciprocal_bounds(q: int, terms: int = 80) -> Interval:
    """Enclose atan(1/q) by consecutive alternating partial sums."""
    if q <= 1 or terms < 1:
        raise ValueError("q must exceed 1 and terms must be positive")
    x = F(1, q)
    s = sum(((-1)**k * x**(2*k+1) / (2*k+1) for k in range(terms)), F(0))
    other = s + (-1)**terms * x**(2*terms+1) / (2*terms+1)
    return Interval(min(s, other), max(s, other))


def pi_bounds(terms: int = 80) -> Interval:
    """Machin formula: pi = 16 atan(1/5) - 4 atan(1/239)."""
    a = atan_reciprocal_bounds(5, terms)
    b = atan_reciprocal_bounds(239, terms)
    return 16*a - 4*b


def exp_neg_point_bounds(x: F, terms: int = 80) -> Interval:
    """Enclose exp(-x), 0 <= x <= 2, by adjacent alternating partial sums."""
    if x < 0 or x > 2 or terms < 1:
        raise ValueError("require 0<=x<=2 and terms>=1")
    s = sum(((-x)**k / factorial(k) for k in range(terms+1)), F(0))
    other = s + (-x)**(terms+1) / factorial(terms+1)
    return Interval(min(s, other), max(s, other))


def exp_neg_bounds(x: F, terms: int = 80) -> Interval:
    """Enclose exp(-x), 0 <= x <= 4, by argument halving and squaring."""
    if x < 0 or x > 4:
        raise ValueError("require 0<=x<=4")
    return exp_neg_point_bounds(x/2, terms).square()


def certificate(alpha=F(1,1000), nu=F(1,100), c=F(21,20),
                T=F(1), terms=80):
    """Return rational intervals for the NS-VR-01A quantities, 0<=T<=1."""
    alpha, nu, c, T = map(F, (alpha, nu, c, T))
    if alpha <= 0 or nu <= 0 or T < 0 or T > 1 or terms < 1:
        raise ValueError("require alpha>0, nu>0, 0<=T<=1, terms>=1")
    p = pi_bounds(terms)
    p2, p4, p6 = p.square(), p.square().square(), p.square().square()*p.square()
    e2, e4 = exp_neg_bounds(2*T, terms), exp_neg_bounds(4*T, terms)
    om_e2, om_e4 = Interval.point(1)-e2, Interval.point(1)-e4

    poly = 96*p4*nu**2 - 32*p2*nu + 3
    first = (c-1)**2*p2*alpha**2*poly*om_e2/16
    second = 15*(c*c-1)**2*p6*alpha**4*om_e4/128
    j_r = first + second
    i_r = j_r/(2*p2)
    i_g = c*c*p4*alpha**2*om_e2
    e0 = F(3,8)*(c-1)**2*alpha**2*p2

    exponent = 4*i_g/nu
    if exponent.lo < 0 or exponent.hi > 2:
        raise ValueError("growth exponent outside supported interval [0,2]")
    # exp(x)=1/exp(-x); monotonicity gives endpoint enclosures.
    neg_at_hi = exp_neg_point_bounds(exponent.hi, terms)
    neg_at_lo = exp_neg_point_bounds(exponent.lo, terms)
    exp_growth = Interval(1/neg_at_lo.hi, 1/neg_at_hi.lo)

    bound = exp_growth*(e0 + 2*i_r/nu)
    exact_error = F(3,8)*(c-1)**2*alpha**2*p2*e2
    return {"pi": p, "J_R": j_r, "I_R": i_r, "I_G": i_g,
            "E0": e0, "growth": exp_growth,
            "error_bound": bound, "exact_error": exact_error}


def decimal_interval(interval: Interval, digits: int = 18) -> tuple[str, str]:
    """Format rational endpoints; display rounding is not used in proof checks."""
    from decimal import Decimal, localcontext
    with localcontext() as ctx:
        ctx.prec = digits + 8
        lo = Decimal(interval.lo.numerator)/Decimal(interval.lo.denominator)
        hi = Decimal(interval.hi.numerator)/Decimal(interval.hi.denominator)
        return format(lo, f".{digits}E"), format(hi, f".{digits}E")
