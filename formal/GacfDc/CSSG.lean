import Mathlib

/-!
# GACF-DC + CSSG: Scalar Residual and Operator Contraction Certificates

This module separates two mathematically different certificates.

* In one dimension, positive scalar division gives an exact residual/error
  identity. No contraction factor is required.
* In a normed space, a preconditioned residual gives an error bound when the
  induced operator norm of I - L̂K is strictly below one.

The operator result assumes bounded linear maps on one normed space and an
explicit induced-operator-norm bound. It does not claim a general unbounded
operator theorem.
-/

namespace GacfDc.CSSG

/-- Membership in a closed interval, including the endpoint ordering. -/
def InBracket (uStar lo hi : ℝ) : Prop :=
  lo ≤ uStar ∧ uStar ≤ hi ∧ lo ≤ hi

/-- A symmetric interval is sound whenever its radius bounds the error. -/
theorem enclosure_sound_of_bound
    (uStar uHat radius : ℝ)
    (hRadiusNonneg : 0 ≤ radius)
    (hErr : |uStar - uHat| ≤ radius) :
    InBracket uStar (uHat - radius) (uHat + radius) := by
  have hAbs : -radius ≤ uStar - uHat ∧
      uStar - uHat ≤ radius := abs_le.mp hErr
  refine ⟨?_, ?_, ?_⟩
  · linarith [hAbs.1]
  · linarith [hAbs.2]
  · linarith

/-- Exact scalar residual/error identity for K > 0 and K u* = f. -/
theorem scalar_residual_error_eq
    (K f uStar uHat : ℝ)
    (hK : 0 < K)
    (hEq : K * uStar = f) :
    |uStar - uHat| = |f - K * uHat| / K := by
  have hResidual : K * (uStar - uHat) = f - K * uHat := by
    calc
      K * (uStar - uHat) = K * uStar - K * uHat := by ring
      _ = f - K * uHat := by rw [hEq]
  have hKne : K ≠ 0 := ne_of_gt hK
  have hDiff : uStar - uHat = (f - K * uHat) / K := by
    apply (eq_div_iff hKne).2
    calc
      (uStar - uHat) * K = K * (uStar - uHat) := by ring
      _ = f - K * uHat := hResidual
  rw [hDiff, abs_div, abs_of_pos hK]

/-- Exact 1D residual enclosure. The radius is |r|/K and does not require
any contraction hypothesis. -/
theorem scalar_residual_enclosure
    (K f uStar uHat : ℝ)
    (hK : 0 < K)
    (hEq : K * uStar = f) :
    InBracket uStar
      (uHat - |f - K * uHat| / K)
      (uHat + |f - K * uHat| / K) := by
  have hRadius : 0 ≤ |f - K * uHat| / K :=
    div_nonneg (abs_nonneg _) (le_of_lt hK)
  have hErr : |uStar - uHat| ≤ |f - K * uHat| / K := by
    rw [scalar_residual_error_eq K f uStar uHat hK hEq]
  exact enclosure_sound_of_bound uStar uHat
    (|f - K * uHat| / K) hRadius hErr

/-- The 1D radius theorem remains true under an arbitrary η < 1 assumption,
but η is not used: scalar division already gives the exact error. This
compatibility theorem is intentionally redundant. -/
theorem scalar_radius_bound_with_redundant_eta
    (K f uStar uHat eta : ℝ)
    (hK : 0 < K)
    (hEq : K * uStar = f)
    (_hEta : eta < 1) :
    |uStar - uHat| ≤ |f - K * uHat| / K := by
  rw [scalar_residual_error_eq K f uStar uHat hK hEq]

/-- Result of the contraction-threshold check. A passing threshold is
only a prerequisite for the CSSG certificate, not a certificate by itself:
the operator-norm bound and residual evidence are still required. -/
inductive ContractionDecision (eta : ℝ) where
  | eligible (hEta : eta < 1)
  | abstain (hEta : ¬ eta < 1)

/-- Deterministic classification for the strict contraction threshold. -/
def decideContraction (eta : ℝ) : ContractionDecision eta :=
  if hEta : eta < 1 then
    .eligible hEta
  else
    .abstain hEta

/-- If the contraction factor is at least one, the CSSG contraction route
abstains. This does not assert that no other certificate can exist. -/
theorem decideContraction_abstains_of_one_le
    (eta : ℝ) (hEta : 1 ≤ eta) :
    decideContraction eta = .abstain (not_lt_of_ge hEta) := by
  simp [decideContraction, not_lt_of_ge hEta]

/-- CSSG operator contraction theorem.

Let K and L be bounded linear maps on a real normed space, with K u* = f.
If the induced operator norm of I - L K is at most η < 1, then the
preconditioned residual gives the certified error radius

  ‖u* - û‖ ≤ ‖L (f - K û)‖ / (1 - η).

The strict η < 1 condition is essential to this division-based contraction
bound. The theorem is stated for bounded linear operators on a single
normed space; broader operator domains require a separate formulation.
-/
theorem operator_contraction_error_bound
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (K L : E →L[ℝ] E)
    (f uStar uHat : E)
    (eta : ℝ)
    (hEq : K uStar = f)
    (hEta : eta < 1)
    (hOperator : ‖(ContinuousLinearMap.id ℝ E - L.comp K)‖ ≤ eta) :
    ‖uStar - uHat‖ ≤
      ‖L (f - K uHat)‖ / (1 - eta) := by
  let A : E →L[ℝ] E := ContinuousLinearMap.id ℝ E - L.comp K
  have hResidual : K (uStar - uHat) = f - K uHat := by
    rw [map_sub, hEq]
  have hA : A (uStar - uHat) =
      (uStar - uHat) - L (f - K uHat) := by
    simp only [A, ContinuousLinearMap.sub_apply,
      ContinuousLinearMap.id_apply, ContinuousLinearMap.comp_apply]
    rw [hResidual]
  have hIdentity :
      L (f - K uHat) + A (uStar - uHat) = uStar - uHat := by
    rw [hA]
    abel
  have hContract :
      ‖A (uStar - uHat)‖ ≤ eta * ‖uStar - uHat‖ := by
    calc
      ‖A (uStar - uHat)‖ ≤ ‖A‖ * ‖uStar - uHat‖ :=
        A.le_opNorm (uStar - uHat)
      _ ≤ eta * ‖uStar - uHat‖ :=
        mul_le_mul_of_nonneg_right hOperator (norm_nonneg _)
  have hNorm :
      ‖uStar - uHat‖ ≤
        ‖L (f - K uHat)‖ + eta * ‖uStar - uHat‖ := by
    calc
      ‖uStar - uHat‖ =
          ‖L (f - K uHat) + A (uStar - uHat)‖ := by
            rw [hIdentity]
      _ ≤ ‖L (f - K uHat)‖ + ‖A (uStar - uHat)‖ :=
        norm_add_le _ _
      _ ≤ ‖L (f - K uHat)‖ + eta * ‖uStar - uHat‖ :=
        add_le_add_left hContract _
  have hNumerator :
      (1 - eta) * ‖uStar - uHat‖ ≤ ‖L (f - K uHat)‖ := by
    nlinarith [hNorm]
  have hDenominator : 0 < 1 - eta := by
    linarith
  apply (le_div_iff₀ hDenominator).2
  simpa [mul_comm] using hNumerator

end GacfDc.CSSG
