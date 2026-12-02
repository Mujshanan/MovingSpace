import Mathlib

/-!
# GACF-DC-LO-01: Local Optimality versus Two-Node Small-Gain Admissibility

Self-contained scalar two-node result. Separate optimization of the two
cross-gains does not imply the coupled cycle small-gain inequality.

At equality, the explicit vector (1, g21/d2) is a nonzero fixed point of
the normalized off-diagonal gain map.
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

/-- A feasible point globally maximizes U on S. -/
def IsGlobalMaxOn (U : ℝ → ℝ) (S : ℝ → Prop) (gStar : ℝ) : Prop :=
  S gStar ∧ ∀ g, S g → U g ≤ U gStar

/-- Backwards-compatible name from the initial statement. Its definition
is global maximization, not neighborhood-local optimality. -/
abbrev IsLocalOpt := IsGlobalMaxOn

/-- Separate global optima do not rescue a combined loop whose cross-gain
product is at least the dissipation product. The optimality assumptions
are intentionally not used in the contradiction. -/
theorem local_opt_violates_small_gain
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12Star) (hg21 : 0 ≤ g21Star)
    (U1 U2 : ℝ → ℝ) (S1 S2 : ℝ → Prop)
    (_hOpt1 : IsGlobalMaxOn U1 S1 g12Star)
    (_hOpt2 : IsGlobalMaxOn U2 S2 g21Star)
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

/-- The normalized off-diagonal gain map D⁻¹G, represented as a map
on pairs of real numbers. -/
def normalizedGainMap (d1 d2 g12 g21 : ℝ) (y : ℝ × ℝ) : ℝ × ℝ :=
  (g12 / d1 * y.2, g21 / d2 * y.1)

/-- The boundary witness is a fixed point of D⁻¹G. -/
theorem boundary_witness_fixed
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg21_pos : 0 < g21Star)
    (hBoundary : g12Star * g21Star = d1 * d2) :
    ∃ y : ℝ × ℝ, y ≠ (0, 0) ∧
      normalizedGainMap d1 d2 g12Star g21Star y = y := by
  obtain ⟨y1, y2, hy1, hy2, h1, h2⟩ :=
    nontrivial_witness_at_boundary d1 d2 g12Star g21Star
      hd1 hd2 hg21_pos hBoundary
  have hd1ne : d1 ≠ 0 := ne_of_gt hd1
  have hd2ne : d2 ≠ 0 := ne_of_gt hd2
  refine ⟨(y1, y2), ?_, ?_⟩
  · intro hzero
    have hfst : y1 = 0 := congrArg Prod.fst hzero
    linarith
  · apply Prod.ext
    · dsimp [normalizedGainMap]
      apply (eq_div_iff hd1ne).2
      nlinarith [h1]
    · dsimp [normalizedGainMap]
      apply (eq_div_iff hd2ne).2
      nlinarith [h2]

/-- At the boundary the normalized gain map therefore has eigenvalue one
in the elementary real-eigenvector sense. -/
theorem boundary_has_eigenvalue_one
    (d1 d2 g12Star g21Star : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg21_pos : 0 < g21Star)
    (hBoundary : g12Star * g21Star = d1 * d2) :
    ∃ y : ℝ × ℝ, y ≠ (0, 0) ∧
      normalizedGainMap d1 d2 g12Star g21Star y = 1 • y := by
  obtain ⟨y, hy0, hy⟩ :=
    boundary_witness_fixed d1 d2 g12Star g21Star
      hd1 hd2 hg21_pos hBoundary
  refine ⟨y, hy0, ?_⟩
  simpa using hy

end GacfDc.LocalOpt
