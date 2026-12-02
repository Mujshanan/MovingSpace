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

end MovingSpaceFormal
