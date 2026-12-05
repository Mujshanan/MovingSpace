import Mathlib

/-!
# Scalar Woodbury output certificate

This module formalizes the scalar inequality used after a domain adapter
has independently bounded the four-member Woodbury factors.

It does NOT formalize the matrix Woodbury identity, derive the factors
from a stiffness matrix, or certify the interval linear algebra.
-/

namespace ASTT.Instances.WoodburyCertificate

def correction (p t c z : ℝ) : ℝ := p * t * c * z

def radius (P C Z G : ℝ) : ℝ :=
  P * (1 / (1 - C * G)) * C * Z

theorem denominator_positive
    (C G : ℝ) (hC : 0 ≤ C) (hG : 0 ≤ G)
    (hcontract : C * G < 1) :
    0 < 1 - C * G := by
  linarith

theorem abs_product_bound
    (p t c z P T C Z : ℝ)
    (hp : |p| ≤ P) (ht : |t| ≤ T)
    (hc : |c| ≤ C) (hz : |z| ≤ Z)
    (hP : 0 ≤ P) (hT : 0 ≤ T)
    (hC : 0 ≤ C) (hZ : 0 ≤ Z) :
    |p * t * c * z| ≤ P * T * C * Z := by
  have hpt : |p| * |t| ≤ P * T :=
    mul_le_mul hp ht (abs_nonneg t) hP
  have hptc : (|p| * |t|) * |c| ≤ (P * T) * C :=
    mul_le_mul hpt hc (abs_nonneg c) (mul_nonneg hP hT)
  have hfinal :
      ((|p| * |t|) * |c|) * |z| ≤ ((P * T) * C) * Z :=
    mul_le_mul hptc hz (abs_nonneg z)
      (mul_nonneg (mul_nonneg hP hT) hC)
  calc
    |p * t * c * z| = ((|p| * |t|) * |c|) * |z| := by
      simp only [abs_mul]
    _ ≤ ((P * T) * C) * Z := hfinal
    _ = P * T * C * Z := by ring

/-- Scalar form of the four-member Woodbury correction bound.
The inverse-interaction factor t must already have a certified bound. -/
theorem scalar_correction_bound
    (p t c z P C Z G : ℝ)
    (hp : |p| ≤ P)
    (ht : |t| ≤ 1 / (1 - C * G))
    (hc : |c| ≤ C)
    (hz : |z| ≤ Z)
    (hP : 0 ≤ P) (hC : 0 ≤ C)
    (hZ : 0 ≤ Z) (hG : 0 ≤ G)
    (hcontract : C * G < 1) :
    |correction p t c z| ≤ radius P C Z G := by
  have hden : 0 < 1 - C * G :=
    denominator_positive C G hC hG hcontract
  have hT : 0 ≤ 1 / (1 - C * G) := by
    positivity
  unfold correction radius
  exact abs_product_bound p t c z P (1 / (1 - C * G)) C Z
    hp ht hc hz hP hT hC hZ

theorem radius_nonnegative
    (P C Z G : ℝ)
    (hP : 0 ≤ P) (hC : 0 ≤ C)
    (hZ : 0 ≤ Z) (hG : 0 ≤ G)
    (hcontract : C * G < 1) :
    0 ≤ radius P C Z G := by
  unfold radius
  have hden : 0 < 1 - C * G :=
    denominator_positive C G hC hG hcontract
  positivity

/-- A correction bounded in absolute value lies in its symmetric enclosure. -/
theorem output_enclosure
    (q q0 R : ℝ) (hR : |q - q0| ≤ R) :
    q0 - R ≤ q ∧ q ≤ q0 + R := by
  have h := abs_le.mp hR
  constructor <;> linarith

/-- Two outputs enclosed around the same reference value have diameter at most 2R. -/
theorem diameter_bound
    (q1 q2 q0 R : ℝ)
    (h1 : |q1 - q0| ≤ R)
    (h2 : |q2 - q0| ≤ R) :
    |q1 - q2| ≤ 2 * R := by
  have h2' : |q0 - q2| ≤ R := by
    simpa [abs_sub_comm] using h2
  calc
    |q1 - q2| ≤ |q1 - q0| + |q0 - q2| := abs_sub_le _ _ _
    _ ≤ R + R := add_le_add h1 h2'
    _ = 2 * R := by ring

/-- Sufficient perturbation condition preserving a positive coercivity margin. -/
theorem updated_coercivity_positive
    (mu perturbation : ℝ)
    (hmu : 0 < mu)
    (hperturbation : 0 ≤ perturbation)
    (hsmall : perturbation < mu) :
    0 < mu - perturbation := by
  linarith

end ASTT.Instances.WoodburyCertificate
