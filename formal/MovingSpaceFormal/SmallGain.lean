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

end MovingSpaceFormal
