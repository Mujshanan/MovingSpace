import Mathlib

/-!
# GHRS finite-path capped-slack threshold

This file formalizes the real-valued finite-path reserve threshold.
betweenDelta is represented as a difference of prefix sums, exactly the
sum of reserve draws strictly after i through k.
-/

namespace MovingSpaceFormal.GHRS.CappedSlack

open BigOperators

structure StepCosts (m : ℕ) where
  delta : Fin m → ℝ
  gamma : Fin m → ℝ
  kappa : Fin m → ℝ
  h_delta_nonneg : ∀ i, 0 ≤ delta i
  h_gamma_nonneg : ∀ i, 0 ≤ gamma i
  h_kappa_nonneg : ∀ i, 0 ≤ kappa i

def prefixDelta {m : ℕ} (c : StepCosts m) (k : ℕ) : ℝ :=
  ∑ j ∈ (Finset.univ.filter (fun i : Fin m => i.val < k)), c.delta j

def totalDelta {m : ℕ} (c : StepCosts m) : ℝ :=
  ∑ j : Fin m, c.delta j

/-- Reserve draw strictly after step i through step k. -/
def betweenDelta {m : ℕ} (c : StepCosts m) (i k : Fin m) : ℝ :=
  prefixDelta c (k.val + 1) - prefixDelta c (i.val + 1)

/-- Pairwise horizon-cap feasibility over every interval i ≤ k. -/
def CapFeas {m : ℕ} (c : StepCosts m) (H : ℝ) : Prop :=
  ∀ i k : Fin m, i.val ≤ k.val →
    c.gamma i + betweenDelta c i k ≤ H

def slackAt {m : ℕ} (c : StepCosts m) (H s0 : ℝ) : ℕ → ℝ
  | 0 => s0
  | n + 1 =>
      if h : n < m then
        min (slackAt c H s0 n - c.delta ⟨n, h⟩)
          (H - c.gamma ⟨n, h⟩)
      else slackAt c H s0 n

lemma slackAt_succ {m : ℕ} (c : StepCosts m) (H s0 : ℝ)
    (n : ℕ) (hn : n < m) :
    slackAt c H s0 (n + 1) =
      min (slackAt c H s0 n - c.delta ⟨n, hn⟩)
        (H - c.gamma ⟨n, hn⟩) := by
  simp [slackAt, hn]

lemma totalDelta_eq_prefixDelta_m {m : ℕ} (c : StepCosts m) :
    totalDelta c = prefixDelta c m := by
  unfold totalDelta prefixDelta
  have hset :
      Finset.univ.filter (fun i : Fin m => i.val < m) = Finset.univ := by
    ext i
    simp
  rw [hset]

lemma prefixDelta_mono {m : ℕ} (c : StepCosts m)
    {a b : ℕ} (hab : a ≤ b) :
    prefixDelta c a ≤ prefixDelta c b := by
  unfold prefixDelta
  apply Finset.sum_le_sum_of_subset_of_nonneg
  · intro x hx
    simp only [Finset.mem_filter, Finset.mem_univ, true_and] at hx ⊢
    omega
  · intro x hx hnot
    exact c.h_delta_nonneg x

lemma prefixDelta_le_totalDelta {m : ℕ} (c : StepCosts m)
    {k : ℕ} (hk : k ≤ m) :
    prefixDelta c k ≤ totalDelta c := by
  rw [totalDelta_eq_prefixDelta_m]
  exact prefixDelta_mono c hk

lemma prefixDelta_succ {m : ℕ} (c : StepCosts m)
    (n : ℕ) (hn : n < m) :
    prefixDelta c (n + 1) = prefixDelta c n + c.delta ⟨n, hn⟩ := by
  unfold prefixDelta
  have h_filter :
      Finset.univ.filter (fun i : Fin m => i.val < n + 1) =
        insert ⟨n, hn⟩
          (Finset.univ.filter (fun i : Fin m => i.val < n)) := by
    ext x
    simp only [Finset.mem_filter, Finset.mem_univ, true_and,
      Finset.mem_insert]
    omega
  rw [h_filter, Finset.sum_insert]
  · ring
  · simp

/-- Every capped recurrence value is bounded above by the reserve-only value. -/
lemma slackAt_le_s0_sub_prefixDelta {m : ℕ} (c : StepCosts m)
    (H s0 : ℝ) :
    ∀ k ≤ m, slackAt c H s0 k ≤ s0 - prefixDelta c k
  | 0, _ => by
      simp [slackAt, prefixDelta]
  | n + 1, hk => by
      have hn : n < m := Nat.lt_of_succ_le hk
      have ih := slackAt_le_s0_sub_prefixDelta c H s0 n (Nat.le_of_lt hn)
      rw [slackAt_succ c H s0 n hn]
      have hmin := min_le_left
        (slackAt c H s0 n - c.delta ⟨n, hn⟩)
        (H - c.gamma ⟨n, hn⟩)
      rw [prefixDelta_succ c n hn]
      linarith

/--
The remaining total reserve draw is a lower bound for the capped slack
when the initial slack equals the total reserve draw and all pairwise
horizon-cap constraints hold.
-/
lemma slackAt_ge_remainingDelta {m : ℕ} (c : StepCosts m)
    (H : ℝ) (hCap : CapFeas c H) :
    ∀ k ≤ m,
      totalDelta c - prefixDelta c k ≤ slackAt c H (totalDelta c) k
  | 0, _ => by
      simp [slackAt, prefixDelta]
  | n + 1, hk => by
      have hn : n < m := Nat.lt_of_succ_le hk
      have ih := slackAt_ge_remainingDelta c H hCap n (Nat.le_of_lt hn)
      have hp := prefixDelta_succ c n hn
      rw [slackAt_succ c H (totalDelta c) n hn]
      apply le_min
      · linarith
      · let last : Fin m := ⟨m - 1, by omega⟩
        have hlast : n ≤ last.val := by
          dsimp [last]
          omega
        have hcap := hCap ⟨n, hn⟩ last hlast
        have hlastval : last.val + 1 = m := by
          dsimp [last]
          omega
        unfold betweenDelta at hcap
        rw [hlastval, ← totalDelta_eq_prefixDelta_m, hp] at hcap
        linarith

/-- Feasibility at the exact reserve threshold. -/
theorem slackAt_nonneg_at_totalDelta {m : ℕ} (c : StepCosts m)
    (H : ℝ) (hCap : CapFeas c H)
    (hTotLeH : totalDelta c ≤ H) :
    ∀ k ≤ m, 0 ≤ slackAt c H (totalDelta c) k := by
  intro k hk
  have hrem := slackAt_ge_remainingDelta c H hCap k hk
  have hp := prefixDelta_le_totalDelta c hk
  linarith

/-- Minimality: any smaller initial reserve fails by the final step. -/
theorem slackAt_final_neg_of_lt_totalDelta {m : ℕ}
    (c : StepCosts m) (H s0 : ℝ)
    (hLt : s0 < totalDelta c) :
    slackAt c H s0 m < 0 := by
  have hub := slackAt_le_s0_sub_prefixDelta c H s0 m le_rfl
  rw [← totalDelta_eq_prefixDelta_m] at hub
  linarith

/-- Exact minimum-initial-slack characterization for a cap-feasible path. -/
theorem s0_min_eq_totalDelta {m : ℕ} (c : StepCosts m)
    (H : ℝ) (hCap : CapFeas c H)
    (hTotLeH : totalDelta c ≤ H) :
    (∀ k ≤ m, 0 ≤ slackAt c H (totalDelta c) k) ∧
    (∀ s0 : ℝ, s0 < totalDelta c → slackAt c H s0 m < 0) := by
  exact ⟨slackAt_nonneg_at_totalDelta c H hCap hTotLeH,
    fun s0 hs0 => slackAt_final_neg_of_lt_totalDelta c H s0 hs0⟩

end MovingSpaceFormal.GHRS.CappedSlack
