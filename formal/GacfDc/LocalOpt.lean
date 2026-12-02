import Mathlib

/-!
# GACF-DC: Local Optimality versus Two-Node Small-Gain Contraction

A self-contained formalization of the scalar two-node cycle condition.

For positive internal dissipation factors d1,d2 and nonnegative cross gains
g12,g21, the two-node cycle small-gain inequality is
  g12 * g21 < d1 * d2.

The local-optimality hypotheses are deliberately retained in the first
theorem but are not used: local maximization of separate objectives does
not imply the coupled cycle inequality.

At equality, the explicit vector (1, g21/d2) satisfies the two balance
equations, giving a nonzero fixed vector for the normalized two-node
off-diagonal gain map.
-/

namespace GacfDc.LocalOpt

/-- Parameters of a two-node coupled loop. -/
structure TwoNodeLoop where
  d1 : ℝ
  d2 : ℝ
  g12 : ℝ
  g21 : ℝ
  hd1_pos : 0 < d1
  hd2_pos : 0 < d2
  hg12_nonneg : 0 ≤ g12
  hg21_nonneg : 0 ≤ g21

/-- Scalar two-node cycle small-gain condition. -/
def SmallGain2Node (cfg : TwoNodeLoop) : Prop :=
  cfg.g12 * cfg.g21 < cfg.d1 * cfg.d2

/-- A feasible point globally maximizes the local objective on S. -/
def IsLocalOpt (U : ℝ → ℝ) (S : ℝ → Prop) (gStar : ℝ) : Prop :=
  S gStar ∧ ∀ g, S g → U g ≤ U gStar

/-- Separate local optima do not rescue a combined loop whose cross-gain
product is at least the dissipation product. The optimality assumptions
are intentionally not used in the contradiction. -/
theorem local_opt_violates_small_gain
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12Star) (hg21 : 0 ≤ g21Star)
    (U1 U2 : ℝ → ℝ) (S1 S2 : ℝ → Prop)
    (_hOpt1 : IsLocalOpt U1 S1 g12Star)
    (_hOpt2 : IsLocalOpt U2 S2 g21Star)
    (hExceeds : d1 * d2 ≤ g12Star * g21Star) :
    let cfg : TwoNodeLoop :=
      ⟨d1, d2, g12Star, g21Star, hd1, hd2, hg12, hg21⟩
    ¬ SmallGain2Node cfg := by
  intro hSmall
  exact (not_lt_of_ge hExceeds) hSmall

/-- At the boundary, an explicit nonzero nonnegative vector satisfies
both loop-balance equations. -/
theorem nontrivial_witness_at_boundary
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg21_pos : 0 < g21Star)
    (hBoundary : g12Star * g21Star = d1 * d2) :
    ∃ y1 y2 : ℝ,
      0 < y1 ∧ 0 ≤ y2 ∧
      d1 * y1 = g12Star * y2 ∧
      d2 * y2 = g21Star * y1 := by
  have hd2ne : d2 ≠ 0 := ne_of_gt hd2
  refine ⟨1, g21Star / d2, zero_lt_one,
    div_nonneg (le_of_lt hg21_pos) (le_of_lt hd2), ?_, ?_⟩
  · calc
      d1 * 1 = d1 := by ring
      _ = (d1 * d2) / d2 := by
        rw [mul_div_cancel_right₀ d1 hd2ne]
      _ = (g12Star * g21Star) / d2 := by rw [hBoundary]
      _ = g12Star * (g21Star / d2) := by ring
  · calc
      d2 * (g21Star / d2) = g21Star := by
        field_simp
      _ = g21Star * 1 := by ring

/-- The boundary witness is nontrivial as a pair. -/
theorem boundary_witness_nonzero
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg21_pos : 0 < g21Star)
    (hBoundary : g12Star * g21Star = d1 * d2) :
    ∃ y1 y2 : ℝ,
      (y1, y2) ≠ (0, 0) ∧
      d1 * y1 = g12Star * y2 ∧
      d2 * y2 = g21Star * y1 := by
  obtain ⟨y1, y2, hy1, hy2, h1, h2⟩ :=
    nontrivial_witness_at_boundary d1 d2 g12Star g21Star
      hd1 hd2 hg21_pos hBoundary
  refine ⟨y1, y2, ?_, h1, h2⟩
  intro hzero
  have : y1 = 0 := by
    exact congrArg Prod.fst hzero
  linarith

end GacfDc.LocalOpt
