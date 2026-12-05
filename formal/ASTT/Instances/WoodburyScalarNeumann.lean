import Mathlib
import ASTT.Instances.WoodburyNeumann
import ASTT.Instances.WoodburyCertificate

/-!
# Scalar Neumann-to-output certificate

This module composes the Neumann inverse theorem with the scalar
Woodbury output enclosure. It is a scalar special case, not yet the
operator-norm theorem for the concrete rank-four matrix update.
-/

namespace ASTT.Instances.WoodburyScalarNeumann

open ASTT.Instances.WoodburyNeumann
open ASTT.Instances.WoodburyCertificate

/-- In the nonnegative scalar case, a contractive reduced interaction
directly supplies the inverse factor required by the scalar output
certificate, yielding a symmetric response enclosure. -/
theorem scalar_neumann_output_enclosure
    (p C G z P Z : ℝ)
    (hp : |p| ≤ P)
    (hz : |z| ≤ Z)
    (hP : 0 ≤ P)
    (hC : 0 ≤ C)
    (hG : 0 ≤ G)
    (hZ : 0 ≤ Z)
    (hcontract : C * G < 1) :
    |correction p (neumannInverse (C * G)) C z| ≤
      radius P C Z G ∧
    P * (1 / (1 - C * G)) * C * Z ≥ 0 := by
  have hinv :=
    reduced_interaction_inverse_factor_bound (C : ℝ) (G : ℝ) (by
      simpa [Real.norm_eq_abs, abs_of_nonneg hC, abs_of_nonneg hG] using hcontract)
  have ht : |neumannInverse (C * G)| ≤ 1 / (1 - C * G) := by
    have h := hinv.2.2
    simpa [Real.norm_eq_abs, abs_of_nonneg hC, abs_of_nonneg hG,
      one_div] using h
  have hbound :=
    scalar_correction_bound p (neumannInverse (C * G)) C z P C Z G
      hp ht (by
        rw [abs_of_nonneg hC])
      hz hP hC hZ hG hcontract
  have hnonneg := radius_nonnegative P C Z G hP hC hZ hG hcontract
  exact ⟨hbound, hnonneg⟩

/-- The scalar output correction lies in the symmetric interval around
the reference output. -/
theorem scalar_neumann_symmetric_enclosure
    (q0 p C G z P Z : ℝ)
    (hp : |p| ≤ P)
    (hz : |z| ≤ Z)
    (hP : 0 ≤ P)
    (hC : 0 ≤ C)
    (hG : 0 ≤ G)
    (hZ : 0 ≤ Z)
    (hcontract : C * G < 1) :
    q0 - radius P C Z G ≤
        q0 - correction p (neumannInverse (C * G)) C z ∧
      q0 - correction p (neumannInverse (C * G)) C z ≤
        q0 + radius P C Z G := by
  obtain ⟨hbound, _⟩ :=
    scalar_neumann_output_enclosure p C G z P Z hp hz hP hC hG hZ hcontract
  apply output_enclosure
  simpa [abs_neg, sub_eq_add_neg, correction] using hbound

end ASTT.Instances.WoodburyScalarNeumann
