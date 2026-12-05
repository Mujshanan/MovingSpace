import Mathlib
import ASTT.Instances.WoodburyNeumann

/-!
# Operator-to-output Woodbury certificate

The reduced interaction is represented as a bounded endomorphism of a
real normed space. The output and update vector are bounded linear maps.
This gives the matrix-independent operator-norm estimate needed before
instantiating a concrete four-member FEM adapter.
-/

namespace ASTT.Instances.WoodburyOperatorOutput

open ASTT.Instances.WoodburyNeumann

variable {E : Type*}
variable [NormedAddCommGroup E] [NormedSpace ℝ E] [CompleteSpace E]

/-- The scalar output correction p((I + C G)⁻¹(C z(1))). -/
def correction
    (p : E →L[ℝ] ℝ)
    (C G : E →L[ℝ] E)
    (z : ℝ →L[ℝ] E) : ℝ :=
  p (neumannInverse (C * G) (C (z 1)))

/-- Operator-norm bound for the scalar output correction. The only
contraction assumption is on the reduced interaction C*G; the factor
norms of p, C, and z bound the input/output maps. -/
theorem correction_abs_bound
    (p : E →L[ℝ] ℝ)
    (C G : E →L[ℝ] E)
    (z : ℝ →L[ℝ] E)
    (hcontract : ‖C‖ * ‖G‖ < 1) :
    |correction p C G z| ≤
      ‖p‖ * (1 - ‖C‖ * ‖G‖)⁻¹ * ‖C‖ * ‖z‖ := by
  have hinv := reduced_interaction_inverse_factor_bound C G hcontract
  have hden : 0 < 1 - ‖C‖ * ‖G‖ := by
    linarith
  have hp0 : 0 ≤ ‖p‖ := norm_nonneg _
  have hC0 : 0 ≤ ‖C‖ := norm_nonneg _
  have hz0 : 0 ≤ ‖z‖ := norm_nonneg _
  have hT0 : 0 ≤ (1 - ‖C‖ * ‖G‖)⁻¹ := by positivity
  have hz1 : ‖z 1‖ ≤ ‖z‖ := by
    simpa using (z.le_opNorm (1 : ℝ))
  have hCz : ‖C (z 1)‖ ≤ ‖C‖ * ‖z‖ := by
    calc
      ‖C (z 1)‖ ≤ ‖C‖ * ‖z 1‖ := C.le_opNorm (z 1)
      _ ≤ ‖C‖ * ‖z‖ := by
        exact mul_le_mul_of_nonneg_left hz1 hC0
  have hTz :
      ‖neumannInverse (C * G) (C (z 1))‖ ≤
        (1 - ‖C‖ * ‖G‖)⁻¹ * (‖C‖ * ‖z‖) := by
    calc
      ‖neumannInverse (C * G) (C (z 1))‖ ≤
          ‖neumannInverse (C * G)‖ * ‖C (z 1)‖ :=
        (neumannInverse (C * G)).le_opNorm (C (z 1))
      _ ≤ (1 - ‖C‖ * ‖G‖)⁻¹ * (‖C‖ * ‖z‖) := by
        exact mul_le_mul hinv.2.2 hCz (norm_nonneg _) hT0
  have hfinal :
      ‖p (neumannInverse (C * G) (C (z 1)))‖ ≤
        ‖p‖ * ((1 - ‖C‖ * ‖G‖)⁻¹ * (‖C‖ * ‖z‖)) := by
    calc
      ‖p (neumannInverse (C * G) (C (z 1)))‖ ≤
          ‖p‖ * ‖neumannInverse (C * G) (C (z 1))‖ :=
        p.le_opNorm _
      _ ≤ ‖p‖ * ((1 - ‖C‖ * ‖G‖)⁻¹ * (‖C‖ * ‖z‖)) :=
        mul_le_mul_of_nonneg_left hTz hp0
  rw [correction]
  calc
    |p (neumannInverse (C * G) (C (z 1)))| =
        ‖p (neumannInverse (C * G) (C (z 1)))‖ := by
          rw [Real.norm_eq_abs]
    _ ≤ ‖p‖ * ((1 - ‖C‖ * ‖G‖)⁻¹ * (‖C‖ * ‖z‖)) := hfinal
    _ = ‖p‖ * (1 - ‖C‖ * ‖G‖)⁻¹ * ‖C‖ * ‖z‖ := by ring

/-- Symmetric scalar output enclosure around a reference output. -/
theorem output_enclosure
    (q0 : ℝ)
    (p : E →L[ℝ] ℝ)
    (C G : E →L[ℝ] E)
    (z : ℝ →L[ℝ] E)
    (hcontract : ‖C‖ * ‖G‖ < 1) :
    q0 - ‖p‖ * (1 - ‖C‖ * ‖G‖)⁻¹ * ‖C‖ * ‖z‖ ≤
        q0 - correction p C G z ∧
      q0 - correction p C G z ≤
        q0 + ‖p‖ * (1 - ‖C‖ * ‖G‖)⁻¹ * ‖C‖ * ‖z‖ := by
  have hbound := correction_abs_bound p C G z hcontract
  have h := abs_le.mp hbound
  constructor <;> linarith

end ASTT.Instances.WoodburyOperatorOutput
