import Mathlib

namespace MovingSpaceFormal

/--
Compactness supplies a convergent subsequence of any sequence contained
in a compact subset of a metric space. This is the extraction step used
after choosing a subsequence that realizes the limsup of one target
coordinate.
-/
theorem compact_sequence_has_convergent_subsequence
    {α : Type*} [MetricSpace α] {K : Set α}
    (hK : IsCompact K) (x : ℕ → α)
    (hx : ∀ n, x n ∈ K) :
    ∃ l : ℕ → ℕ, StrictMono l ∧
      ∃ a ∈ K, Tendsto (fun n => x (l n)) atTop (𝓝 a) := by
  rcases hK.tendsto_subseq hx with ⟨a, ha, l, hl, hlim⟩
  exact ⟨l, hl, a, ha, by simpa [Function.comp] using hlim⟩

/--
Order is preserved when two real sequences converge and the pointwise
inequality holds. This is the scalar limit-passage lemma needed for the
recurrence after the common finite-network subsequence has been extracted.
-/
theorem le_of_tendsto_add
    {a b c : ℕ → ℝ} {A B C : ℝ}
    (ha : Tendsto a atTop (𝓝 A))
    (hb : Tendsto b atTop (𝓝 B))
    (hc : Tendsto c atTop (𝓝 C))
    (habc : ∀ n, a n ≤ b n + c n) :
    A ≤ B + C := by
  have hbc : Tendsto (fun n => b n + c n) atTop (𝓝 (B + C)) :=
    hb.add hc
  exact le_of_tendsto_of_tendsto' ha hbc habc

end MovingSpaceFormal
