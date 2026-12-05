import Mathlib

/-!
# Neumann inverse for contractive updates

For a complete normed ring with normalized unit, this module constructs
the inverse of 1 + a by its Neumann series whenever ‖a‖ < 1.
The result is algebraic/norm-theoretic; an application must still supply
rigorous bounds for the norm of its concrete operator.
-/

namespace ASTT.Instances.WoodburyNeumann

variable {R : Type*} [NormedRing R] [NormOneClass R]
variable [HasSummableGeomSeries R]

/-- The Neumann-series candidate for the inverse of 1 + a. -/
def neumannInverse (a : R) : R :=
  ∑' n : ℕ, (-a) ^ n

/-- The Neumann candidate is a left inverse of 1 + a. -/
theorem neumann_left_inverse (a : R) (ha : ‖a‖ < 1) :
    (1 + a) * neumannInverse a = 1 := by
  have hneg : ‖-a‖ < 1 := by simpa using ha
  simpa [neumannInverse] using
    (mul_neg_geom_series (-a) hneg)

/-- The Neumann candidate is a right inverse of 1 + a. -/
theorem neumann_right_inverse (a : R) (ha : ‖a‖ < 1) :
    neumannInverse a * (1 + a) = 1 := by
  have hneg : ‖-a‖ < 1 := by simpa using ha
  simpa [neumannInverse] using
    (geom_series_mul_neg (-a) hneg)

/-- The Neumann candidate has the standard geometric norm bound. -/
theorem neumann_inverse_norm_bound (a : R) (ha : ‖a‖ < 1) :
    ‖neumannInverse a‖ ≤ (1 - ‖a‖)⁻¹ := by
  have hneg : ‖-a‖ < 1 := by simpa using ha
  have hbound :=
    tsum_geometric_le_of_norm_lt_one (-a) hneg
  simpa [neumannInverse, norm_neg] using hbound

/-- The reduced Woodbury interaction is contractive when the factor
norm product is below one. This establishes invertibility and a norm
bound in terms of the actual product norm ‖C*G‖. -/
theorem reduced_interaction_inverse
    (C G : R) (hcontract : ‖C‖ * ‖G‖ < 1) :
    (1 + C * G) * neumannInverse (C * G) = 1 ∧
    neumannInverse (C * G) * (1 + C * G) = 1 ∧
    ‖neumannInverse (C * G)‖ ≤ (1 - ‖C * G‖)⁻¹ := by
  have hnorm : ‖C * G‖ < 1 := by
    calc
      ‖C * G‖ ≤ ‖C‖ * ‖G‖ := norm_mul_le C G
      _ < 1 := hcontract
  exact ⟨neumann_left_inverse (C * G) hnorm,
    neumann_right_inverse (C * G) hnorm,
    neumann_inverse_norm_bound (C * G) hnorm⟩

end ASTT.Instances.WoodburyNeumann


/-- The reduced interaction inverse is bounded using the product of
the independently bounded factor norms. This is the denominator form
needed by the scalar Woodbury output certificate. -/
theorem reduced_interaction_inverse_factor_bound
    (C G : R) (hcontract : ‖C‖ * ‖G‖ < 1) :
    (1 + C * G) * neumannInverse (C * G) = 1 ∧
    neumannInverse (C * G) * (1 + C * G) = 1 ∧
    ‖neumannInverse (C * G)‖ ≤ (1 - ‖C‖ * ‖G‖)⁻¹ := by
  obtain ⟨hleft, hright, hbound⟩ :=
    reduced_interaction_inverse C G hcontract
  have hdenFactor : 0 < 1 - ‖C‖ * ‖G‖ := by
    linarith
  have hdenOrder :
      1 - ‖C‖ * ‖G‖ ≤ 1 - ‖C * G‖ := by
    have hmul := norm_mul_le C G
    linarith
  have hinvOrder :
      (1 - ‖C * G‖)⁻¹ ≤ (1 - ‖C‖ * ‖G‖)⁻¹ := by
    simpa [one_div] using
      (one_div_le_one_div_of_le hdenFactor hdenOrder)
  exact ⟨hleft, hright, le_trans hbound hinvOrder⟩
