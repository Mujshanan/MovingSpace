import Mathlib

/-!
# GACF-DC-LO-02: Two-Node Spectral-Radius Formula

For the normalized off-diagonal two-node gain operator

  A (y1,y2) = (g12/d1 * y2, g21/d2 * y1),

the characteristic equation is λ² = (g12*g21)/(d1*d2).  Since the
cross-gains are nonnegative and d1,d2 are positive, the two eigenvalues
are ±sqrt((g12*g21)/(d1*d2)); hence the spectral radius is that square
root.  This file formalizes the scalar spectral-radius formula and its
strict-contraction/boundary/supercritical trichotomy, together with the
eigenvalue equation for the normalized gain operator.
-/

namespace GacfDc.TwoNodeSpectralRadius

/-- Product of the two normalized off-diagonal gains. -/
def cycleRatio (d1 d2 g12 g21 : ℝ) : ℝ :=
  (g12 * g21) / (d1 * d2)

/-- Closed-form spectral radius of the normalized two-node gain operator. -/
def twoNodeSpectralRadius (d1 d2 g12 g21 : ℝ) : ℝ :=
  Real.sqrt (cycleRatio d1 d2 g12 g21)

/-- The normalized two-node gain operator, written componentwise. -/
def normalizedGainMap (d1 d2 g12 g21 : ℝ) (y : ℝ × ℝ) : ℝ × ℝ :=
  (g12 / d1 * y.2, g21 / d2 * y.1)

/-- An eigenpair of the normalized two-node gain operator. -/
def IsEigenpair (d1 d2 g12 g21 λ y1 y2 : ℝ) : Prop :=
  (y1 ≠ 0 ∨ y2 ≠ 0) ∧
    g12 / d1 * y2 = λ * y1 ∧
    g21 / d2 * y1 = λ * y2

theorem cycleRatio_nonneg
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    0 ≤ cycleRatio d1 d2 g12 g21 := by
  unfold cycleRatio
  exact div_nonneg (mul_nonneg hg12 hg21)
    (le_of_lt (mul_pos hd1 hd2))

/-- Every real eigenvalue satisfies the two-node characteristic equation. -/
theorem eigenvalue_sq_eq_cycleRatio
    (d1 d2 g12 g21 λ y1 y2 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hEig : IsEigenpair d1 d2 g12 g21 λ y1 y2) :
    λ ^ 2 = cycleRatio d1 d2 g12 g21 := by
  rcases hEig with ⟨hvec, h₁, h₂⟩
  have hd1ne : d1 ≠ 0 := ne_of_gt hd1
  have hd2ne : d2 ≠ 0 := ne_of_gt hd2
  by_cases hy1 : y1 = 0
  · have hy2 : y2 ≠ 0 := by
      rcases hvec with h | h
      · exact (hy1 h).elim
      · exact h
    subst y1
    have hg12zero : g12 / d1 = 0 := by
      have hmul : (g12 / d1) * y2 = 0 := by simpa [hy1] using h₁
      exact (mul_eq_zero.mp hmul).resolve_right hy2
    have hλzero : λ = 0 := by
      have := h₂
      simp at this
      exact (mul_eq_zero.mp this).resolve_right hy2
    rw [hλzero, cycleRatio]
    field_simp at hg12zero ⊢
    nlinarith
  · by_cases hy2 : y2 = 0
    · subst y2
      have hλzero : λ = 0 := by
        have := h₁
        simp at this
        exact (mul_eq_zero.mp this).resolve_right hy1
      have hg21zero : g21 / d2 = 0 := by
        have hmul : (g21 / d2) * y1 = 0 := by
          simpa [hλzero] using h₂
        exact (mul_eq_zero.mp hmul).resolve_right hy1
      rw [hλzero, cycleRatio]
      field_simp at hg21zero ⊢
      nlinarith
    · have hmul : (g12 / d1) * (g21 / d2) * y1 =
          λ ^ 2 * y1 := by
        calc
          (g12 / d1) * (g21 / d2) * y1
              = (g12 / d1) * (λ * y2) := by rw [h₂]
          _ = λ * ((g12 / d1) * y2) := by ring
          _ = λ * (λ * y1) := by rw [h₁]
          _ = λ ^ 2 * y1 := by ring
      have hcoeff : (g12 / d1) * (g21 / d2) = λ ^ 2 :=
        mul_right_cancel₀ hy1 hmul
      rw [cycleRatio]
      calc
        λ ^ 2 = (g12 / d1) * (g21 / d2) := hcoeff.symm
        _ = g12 * g21 / (d1 * d2) := by field_simp


/-- The square root in the closed-form radius squares to the cycle ratio. -/
theorem spectralRadius_sq
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    (twoNodeSpectralRadius d1 d2 g12 g21) ^ 2 =
      cycleRatio d1 d2 g12 g21 := by
  unfold twoNodeSpectralRadius
  exact Real.sq_sqrt
    (cycleRatio_nonneg d1 d2 g12 g21 hd1 hd2 hg12 hg21)

/-- The product of the normalized off-diagonal entries is the cycle ratio. -/
theorem normalizedProduct_eq_cycleRatio
    (d1 d2 g12 g21 : ℝ) (hd1 : 0 < d1) (hd2 : 0 < d2) :
    (g12 / d1) * (g21 / d2) = cycleRatio d1 d2 g12 g21 := by
  unfold cycleRatio
  field_simp [ne_of_gt hd1, ne_of_gt hd2]

/-- The positive square-root eigenvalue exists, including the degenerate
zero-product case. -/
theorem exists_eigenpair_spectralRadius
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    ∃ y1 y2 : ℝ,
      IsEigenpair d1 d2 g12 g21
        (twoNodeSpectralRadius d1 d2 g12 g21) y1 y2 := by
  let a : ℝ := g12 / d1
  let b : ℝ := g21 / d2
  let r : ℝ := twoNodeSpectralRadius d1 d2 g12 g21
  have ha : 0 ≤ a := div_nonneg hg12 (le_of_lt hd1)
  have hb : 0 ≤ b := div_nonneg hg21 (le_of_lt hd2)
  have hab : a * b = cycleRatio d1 d2 g12 g21 := by
    dsimp [a, b]
    exact normalizedProduct_eq_cycleRatio d1 d2 g12 g21 hd1 hd2
  have hr0 : 0 ≤ r := by
    dsimp [r, twoNodeSpectralRadius]
    exact Real.sqrt_nonneg _
  have hrsq : r ^ 2 = a * b := by
    dsimp [r]
    rw [spectralRadius_sq d1 d2 g12 g21 hd1 hd2 hg12 hg21]
    exact hab.symm
  by_cases hab0 : a * b = 0
  · rcases mul_eq_zero.mp hab0 with ha0 | hb0
    · have hr : r = 0 := by nlinarith [hrsq]
      refine ⟨0, 1, Or.inr one_ne_zero, ?_, ?_⟩
      · change a * 1 = r * 0
        simp [ha0, hr]
      · change b * 0 = r * 1
        simp [hr]
    · have hr : r = 0 := by nlinarith [hrsq]
      refine ⟨1, 0, Or.inl one_ne_zero, ?_, ?_⟩
      · change a * 0 = r * 1
        simp [hr]
      · change b * 1 = r * 0
        simp [hb0, hr]
  · have hrne : r ≠ 0 := by
      intro hzero
      apply hab0
      nlinarith [hrsq]
    have hr : 0 < r := lt_of_le_of_ne hr0 (Ne.symm hrne)
    refine ⟨r, b, Or.inl (ne_of_gt hr), ?_, ?_⟩
    · change a * b = r * r
      nlinarith [hrsq]
    · change b * r = r * b
      ring

/-- The absolute value of every real eigenvalue is the closed-form radius. -/
theorem eigenvalue_abs_eq_spectralRadius
    (d1 d2 g12 g21 λ y1 y2 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21)
    (hEig : IsEigenpair d1 d2 g12 g21 λ y1 y2) :
    |λ| = twoNodeSpectralRadius d1 d2 g12 g21 := by
  have hλ := eigenvalue_sq_eq_cycleRatio
    d1 d2 g12 g21 λ y1 y2 hd1 hd2 hEig
  have hr := spectralRadius_sq d1 d2 g12 g21 hd1 hd2 hg12 hg21
  have hnonneg := Real.sqrt_nonneg (cycleRatio d1 d2 g12 g21)
  unfold twoNodeSpectralRadius
  nlinarith [sq_abs λ]

/-- The set of absolute values of real eigenvalues of the normalized
two-node operator is the singleton containing the closed-form radius. -/
def eigenvalueAbsSet (d1 d2 g12 g21 : ℝ) : Set ℝ :=
  {x | ∃ λ y1 y2, IsEigenpair d1 d2 g12 g21 λ y1 y2 ∧ x = |λ|}

theorem eigenvalueAbsSet_eq_singleton
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    eigenvalueAbsSet d1 d2 g12 g21 =
      {twoNodeSpectralRadius d1 d2 g12 g21} := by
  ext x
  constructor
  · rintro ⟨λ, y1, y2, hEig, rfl⟩
    exact eigenvalue_abs_eq_spectralRadius
      d1 d2 g12 g21 λ y1 y2 hd1 hd2 hg12 hg21 hEig
  · intro hx
    have hx' : x = twoNodeSpectralRadius d1 d2 g12 g21 := by
      simpa using hx
    subst x
    obtain ⟨y1, y2, hEig⟩ :=
      exists_eigenpair_spectralRadius d1 d2 g12 g21
        hd1 hd2 hg12 hg21
    exact ⟨twoNodeSpectralRadius d1 d2 g12 g21, y1, y2,
      hEig, by
        have hr0 : 0 ≤ twoNodeSpectralRadius d1 d2 g12 g21 :=
          Real.sqrt_nonneg _
        exact (abs_of_nonneg hr0).symm⟩

/-- Spectral radius defined as the supremum of absolute values of real
eigenvalues of the normalized two-node operator. -/
noncomputable def realSpectralRadius (d1 d2 g12 g21 : ℝ) : ℝ :=
  sSup (eigenvalueAbsSet d1 d2 g12 g21)

/-- The actual real-eigenvalue spectral radius equals the square-root
cycle-gain formula. -/
theorem realSpectralRadius_eq
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    realSpectralRadius d1 d2 g12 g21 =
      twoNodeSpectralRadius d1 d2 g12 g21 := by
  unfold realSpectralRadius
  rw [eigenvalueAbsSet_eq_singleton d1 d2 g12 g21
    hd1 hd2 hg12 hg21]
  simp

/-- Strict spectral contraction is equivalent to the scalar small-gain
inequality g12*g21 < d1*d2. -/
theorem spectralRadius_lt_one_iff
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    twoNodeSpectralRadius d1 d2 g12 g21 < 1 ↔
      g12 * g21 < d1 * d2 := by
  have hq := cycleRatio_nonneg d1 d2 g12 g21 hd1 hd2 hg12 hg21
  have hs := spectralRadius_sq d1 d2 g12 g21 hd1 hd2 hg12 hg21
  have hden : 0 < d1 * d2 := mul_pos hd1 hd2
  constructor
  · intro h
    have hsq : (twoNodeSpectralRadius d1 d2 g12 g21) ^ 2 < 1 := by
      nlinarith [sq_nonneg (twoNodeSpectralRadius d1 d2 g12 g21)]
    rw [hs] at hsq
    have hdiv := (div_lt_iff₀ hden).1 hsq
    exact hdiv
  · intro hprod
    have hq_lt : cycleRatio d1 d2 g12 g21 < 1 := by
      unfold cycleRatio
      exact (div_lt_iff₀ hden).2 hprod
    by_contra hnot
    have hge : 1 ≤ twoNodeSpectralRadius d1 d2 g12 g21 := le_of_not_gt hnot
    nlinarith [hs]

/-- The critical boundary is exactly spectral radius one. -/
theorem spectralRadius_eq_one_iff
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    twoNodeSpectralRadius d1 d2 g12 g21 = 1 ↔
      g12 * g21 = d1 * d2 := by
  have hs := spectralRadius_sq d1 d2 g12 g21 hd1 hd2 hg12 hg21
  have hden : 0 < d1 * d2 := mul_pos hd1 hd2
  constructor
  · intro h
    have hq : cycleRatio d1 d2 g12 g21 = 1 := by
      nlinarith [hs]
    unfold cycleRatio at hq
    exact (div_eq_iff hden.ne').1 hq
  · intro hprod
    have hq : cycleRatio d1 d2 g12 g21 = 1 := by
      unfold cycleRatio
      exact (div_eq_iff hden.ne').2 hprod
    have hnonneg := Real.sqrt_nonneg (cycleRatio d1 d2 g12 g21)
    unfold twoNodeSpectralRadius
    rw [hq]
    exact Real.sqrt_one

/-- Supercritical coupling is exactly spectral radius greater than one. -/
theorem one_lt_spectralRadius_iff
    (d1 d2 g12 g21 : ℝ)
    (hd1 : 0 < d1) (hd2 : 0 < d2)
    (hg12 : 0 ≤ g12) (hg21 : 0 ≤ g21) :
    1 < twoNodeSpectralRadius d1 d2 g12 g21 ↔
      d1 * d2 < g12 * g21 := by
  have hs := spectralRadius_sq d1 d2 g12 g21 hd1 hd2 hg12 hg21
  have hden : 0 < d1 * d2 := mul_pos hd1 hd2
  constructor
  · intro h
    have hsq : 1 < (twoNodeSpectralRadius d1 d2 g12 g21) ^ 2 := by
      nlinarith [sq_nonneg (twoNodeSpectralRadius d1 d2 g12 g21)]
    rw [hs] at hsq
    have hdiv := (lt_div_iff₀ hden).1 hsq
    exact hdiv
  · intro hprod
    have hq : 1 < cycleRatio d1 d2 g12 g21 := by
      unfold cycleRatio
      exact (lt_div_iff₀ hden).2 hprod
    by_contra hnot
    have hle : twoNodeSpectralRadius d1 d2 g12 g21 ≤ 1 := le_of_not_gt hnot
    nlinarith [hs]

end GacfDc.TwoNodeSpectralRadius
