import Mathlib.Data.Real.Basic
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

namespace ASTT_CRT_GHRS_SCALE.UnifiedASTTTheorem

open scoped BigOperators

def unrolledSlack : ℕ → ℝ → ℝ → (ℕ → ℝ) → (ℕ → ℝ) → ℝ
  | 0, s0, _, _, _ => s0
  | n + 1, s0, H, δ, γ =>
      min (unrolledSlack n s0 H δ γ - δ (n + 1)) (H - γ (n + 1))

def unrolledResource : ℕ → ℝ → (ℕ → ℝ) → ℝ
  | 0, w0, _ => w0
  | n + 1, w0, κ => unrolledResource n w0 κ + κ (n + 1)

def globalErrorBound (n : ℕ) (E0 : ℝ) (C ε̃ : ℕ → ℝ) : ℝ :=
  E0 * (∏ j ∈ Finset.Icc 1 n, C j) +
    ∑ i ∈ Finset.Icc 1 n, (ε̃ i * ∏ j ∈ Finset.Icc (i + 1) n, C j)

lemma globalErrorBound_zero (E0 : ℝ) (C ε̃ : ℕ → ℝ) :
    globalErrorBound 0 E0 C ε̃ = E0 := by
  simp [globalErrorBound, Finset.Icc_eq_empty_of_lt]

lemma globalErrorBound_succ (n : ℕ) (hn : 1 ≤ n + 1) (E0 : ℝ) (C ε̃ : ℕ → ℝ) :
    globalErrorBound (n + 1) E0 C ε̃ =
      C (n + 1) * globalErrorBound n E0 C ε̃ + ε̃ (n + 1) := by
  unfold globalErrorBound
  have hprod_main :
      (∏ j ∈ Finset.Icc 1 (n + 1), C j) =
        (∏ j ∈ Finset.Icc 1 n, C j) * C (n + 1) :=
    Finset.prod_Icc_succ_top hn C
  have hsum_split :
      (∑ i ∈ Finset.Icc 1 (n + 1), (ε̃ i * ∏ j ∈ Finset.Icc (i + 1) (n + 1), C j)) =
        (∑ i ∈ Finset.Icc 1 n, (ε̃ i * ∏ j ∈ Finset.Icc (i + 1) (n + 1), C j)) +
          (ε̃ (n + 1) * ∏ j ∈ Finset.Icc ((n + 1) + 1) (n + 1), C j) :=
    Finset.sum_Icc_succ_top hn (fun i => ε̃ i * ∏ j ∈ Finset.Icc (i + 1) (n + 1), C j)
  have hempty_tail : (∏ j ∈ Finset.Icc ((n + 1) + 1) (n + 1), C j) = 1 := by
    simp [Finset.Icc_eq_empty_of_lt (by omega : (n + 1) + 1 > n + 1)]
  have hterm_shift : ∀ i ∈ Finset.Icc 1 n,
      ε̃ i * (∏ j ∈ Finset.Icc (i + 1) (n + 1), C j) =
        C (n + 1) * (ε̃ i * (∏ j ∈ Finset.Icc (i + 1) n, C j)) := by
    intro i hi
    have hle : i + 1 ≤ n + 1 := by
      have := (Finset.mem_Icc.mp hi).2
      omega
    rw [Finset.prod_Icc_succ_top hle C]
    ring
  rw [hprod_main, hsum_split, hempty_tail, mul_one]
  have hsum_mul :
      (∑ i ∈ Finset.Icc 1 n, (ε̃ i * ∏ j ∈ Finset.Icc (i + 1) (n + 1), C j)) =
        C (n + 1) * (∑ i ∈ Finset.Icc 1 n, (ε̃ i * ∏ j ∈ Finset.Icc (i + 1) n, C j)) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl ?_
    intro i hi
    exact hterm_shift i hi
  rw [hsum_mul]
  ring

/-- Prefix-bounded global error bound: proves the estimate at every prefix using
    only the local recurrence for steps strictly below N. -/
theorem global_error_bound_prefix (N : ℕ) (E0 : ℝ) (C ε̃ E : ℕ → ℝ)
    (hBase : E 0 ≤ E0)
    (hCNonneg : ∀ j, 0 ≤ C j)
    (hLocal : ∀ m, m < N → E (m + 1) ≤ C (m + 1) * E m + ε̃ (m + 1)) :
    ∀ k, k ≤ N → E k ≤ globalErrorBound k E0 C ε̃ := by
  intro k hkN
  induction k with
  | zero =>
    rw [globalErrorBound_zero]
    exact hBase
  | succ m ih =>
    have hmN : m ≤ N := by omega
    have hmLt : m < N := by omega
    have hPrev : E m ≤ globalErrorBound m E0 C ε̃ := ih hmN
    rw [globalErrorBound_succ m (by omega : 1 ≤ m + 1)]
    calc
      E (m + 1) ≤ C (m + 1) * E m + ε̃ (m + 1) := hLocal m hmLt
      _ ≤ C (m + 1) * globalErrorBound m E0 C ε̃ + ε̃ (m + 1) := by
          gcongr
          exact hCNonneg (m + 1)

structure TrajectoryHypotheses (N : ℕ) (s0 w0 H B E0 tau : ℝ)
    (δ γ κ C ε̃ E : ℕ → ℝ) where
  hBase : E 0 ≤ E0
  hCNonneg : ∀ j, 0 ≤ C j
  hLocal : ∀ m, m < N → E (m + 1) ≤ C (m + 1) * E m + ε̃ (m + 1)
  hSlackPrefix : ∀ k, k ≤ N → 0 ≤ unrolledSlack k s0 H δ γ
  hResPrefix : ∀ k, k ≤ N → unrolledResource k w0 κ ≤ B
  hTerminalTol : globalErrorBound N E0 C ε̃ ≤ tau

/-- Every prefix satisfies the stated governance feasibility and product--sum
    error bound; the terminal error is bounded by tau. -/
theorem unified_certified_trajectory_theorem
    (N : ℕ) (s0 w0 H B E0 tau : ℝ)
    (δ γ κ C ε̃ E : ℕ → ℝ)
    (hyp : TrajectoryHypotheses N s0 w0 H B E0 tau δ γ κ C ε̃ E) :
    (∀ k, k ≤ N →
      0 ≤ unrolledSlack k s0 H δ γ ∧
      unrolledResource k w0 κ ≤ B ∧
      E k ≤ globalErrorBound k E0 C ε̃) ∧
    (E N ≤ tau) := by
  have hPrefixErr : ∀ k, k ≤ N → E k ≤ globalErrorBound k E0 C ε̃ :=
    global_error_bound_prefix N E0 C ε̃ E hyp.hBase hyp.hCNonneg hyp.hLocal
  refine ⟨?_, ?_⟩
  · intro k hkN
    exact ⟨hyp.hSlackPrefix k hkN, hyp.hResPrefix k hkN, hPrefixErr k hkN⟩
  · exact (hPrefixErr N le_rfl).trans hyp.hTerminalTol

#print axioms unified_certified_trajectory_theorem

end ASTT_CRT_GHRS_SCALE.UnifiedASTTTheorem
