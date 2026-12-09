import Mathlib

namespace MovingSpaceFormal

/--
The raw post-fixed-point inequality obtained after the limsup/subsequence
argument for a finite directed network. edge u v means that node u
contributes a gain to node v. The sum is finite because the node type is
Fin n.
-/
def NetworkPostfixed {n : ℕ}
    (edge : Fin n → Fin n → Prop) [DecidableRel edge]
    (alpha : Fin n → ℝ → ℝ)
    (gamma : Fin n → Fin n → ℝ → ℝ)
    (y : Fin n → ℝ) : Prop :=
  ∀ v, y v ≤ alpha v (y v) +
    ∑ u : Fin n, if edge u v then gamma u v (y u) else 0

/--
Strict nonlinear small-gain condition in its post-fixed-point form:
there is no nonzero nonnegative vector satisfying the network inequality.
This is the condition used by the convergence proof after the limsup
reduction. The bounded-envelope formulation is a separate layer.
-/
def StrictSmallGain {n : ℕ}
    (edge : Fin n → Fin n → Prop) [DecidableRel edge]
    (alpha : Fin n → ℝ → ℝ)
    (gamma : Fin n → Fin n → ℝ → ℝ) : Prop :=
  ∀ y : Fin n → ℝ,
    (∀ v, 0 ≤ y v) →
    (∃ v, y v ≠ 0) →
    ¬ NetworkPostfixed edge alpha gamma y

/--
The algebraic terminal step of DC-03N-Conv:
strict small gain eliminates every nonnegative post-fixed limit vector.
This theorem is independent of the analytic extraction argument.
-/
theorem dc03n_small_gain_eliminates_postfixed
    {n : ℕ}
    (edge : Fin n → Fin n → Prop) [DecidableRel edge]
    (alpha : Fin n → ℝ → ℝ)
    (gamma : Fin n → Fin n → ℝ → ℝ)
    (hSG : StrictSmallGain edge alpha gamma)
    (y : Fin n → ℝ)
    (hy : ∀ v, 0 ≤ y v)
    (hpost : NetworkPostfixed edge alpha gamma y) :
    ∀ v, y v = 0 := by
  intro v
  by_contra hne
  exact hSG y hy ⟨v, hne⟩ hpost

/--
Equivalent function-equality form: under strict small gain, every
nonnegative post-fixed vector is identically zero.
-/
theorem dc03n_postfixed_eq_zero
    {n : ℕ}
    (edge : Fin n → Fin n → Prop) [DecidableRel edge]
    (alpha : Fin n → ℝ → ℝ)
    (gamma : Fin n → Fin n → ℝ → ℝ)
    (hSG : StrictSmallGain edge alpha gamma)
    (y : Fin n → ℝ)
    (hy : ∀ v, 0 ≤ y v)
    (hpost : NetworkPostfixed edge alpha gamma y) :
    y = 0 := by
  funext v
  exact dc03n_small_gain_eliminates_postfixed
    edge alpha gamma hSG y hy hpost v

/--
Two-node linear sufficient small-gain test. If the diagonal terms are
strict contractions and the product of the cross-gains is smaller than
the product of the diagonal dissipation margins, the only nonnegative
post-fixed vector is zero.
-/
theorem dc03n_two_node_linear_small_gain
    (y₁ y₂ q₀ a₂ g₁₂ g₂₁ : ℝ)
    (hy₁ : 0 ≤ y₁) (hy₂ : 0 ≤ y₂)
    (hq₀ : 0 ≤ q₀) (hq₀' : q₀ < 1)
    (ha₂ : 0 ≤ a₂) (ha₂' : a₂ < 1)
    (hg₁₂ : 0 ≤ g₁₂) (hg₂₁ : 0 ≤ g₂₁)
    (hsg : g₁₂ * g₂₁ < (1 - q₀) * (1 - a₂))
    (h₁ : y₁ ≤ q₀ * y₁ + g₁₂ * y₂)
    (h₂ : y₂ ≤ a₂ * y₂ + g₂₁ * y₁) :
    y₁ = 0 ∧ y₂ = 0 := by
  have h₁' : (1 - q₀) * y₁ ≤ g₁₂ * y₂ := by
    nlinarith
  have h₂' : (1 - a₂) * y₂ ≤ g₂₁ * y₁ := by
    nlinarith
  have hA : 0 ≤ 1 - a₂ := by linarith
  have h₁s : (1 - a₂) * ((1 - q₀) * y₁) ≤
      (1 - a₂) * (g₁₂ * y₂) :=
    mul_le_mul_of_nonneg_left h₁' hA
  have h₂s : g₁₂ * ((1 - a₂) * y₂) ≤
      g₁₂ * (g₂₁ * y₁) :=
    mul_le_mul_of_nonneg_left h₂' hg₁₂
  have hprod : ((1 - q₀) * (1 - a₂)) * y₁ ≤
      (g₁₂ * g₂₁) * y₁ := by
    calc
      ((1 - q₀) * (1 - a₂)) * y₁ =
          (1 - a₂) * ((1 - q₀) * y₁) := by ring
      _ ≤ (1 - a₂) * (g₁₂ * y₂) := h₁s
      _ = g₁₂ * ((1 - a₂) * y₂) := by ring
      _ ≤ g₁₂ * (g₂₁ * y₁) := h₂s
      _ = (g₁₂ * g₂₁) * y₁ := by ring
  have hy₁eq : y₁ = 0 := by
    by_contra hne
    have hy₁pos : 0 < y₁ := lt_of_le_of_ne hy₁ (Ne.symm hne)
    have hstrict :
        0 < ((1 - q₀) * (1 - a₂) - g₁₂ * g₂₁) * y₁ :=
      mul_pos (sub_pos.mpr hsg) hy₁pos
    nlinarith
  have hy₂eq : y₂ = 0 := by
    by_contra hne
    have hy₂pos : 0 < y₂ := lt_of_le_of_ne hy₂ (Ne.symm hne)
    rw [hy₁eq] at h₂
    nlinarith
  exact ⟨hy₁eq, hy₂eq⟩

end MovingSpaceFormal
