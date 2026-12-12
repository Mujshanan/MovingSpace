import Mathlib.Topology.Separation

/-!
# Closed-set limit lemma for moving trial spaces

This module isolates the topological argument needed to show that a strong
limit of vectors in a closed trial-space closure remains in that closure.
The application to a discrete derivative must separately establish that its
difference quotients belong to the closed set and converge in the ambient
norm topology.
-/

namespace MovingSpaceFormal

/-- A limit of an eventually set-valued net belongs to a closed set. -/
theorem limit_mem_of_eventually_mem_closed
    {X : Type*} [TopologicalSpace X]
    {s : Set X} {ι : Type*} {l : Filter ι}
    {f : ι → X} {x : X}
    (hs : IsClosed s)
    (hlim : Tendsto f l (𝓝 x))
    (hmem : ∀ᶠ i in l, f i ∈ s) :
    x ∈ s := by
  exact hs.mem_of_tendsto hlim hmem

/--
A convenient specialization for a normed space: strong convergence of a
family whose values eventually lie in a closed subspace preserves membership.
-/
theorem strong_limit_mem_of_eventually_mem_closed
    {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    {W : Submodule ℝ E} {ι : Type*} {l : Filter ι}
    {f : ι → E} {x : E}
    (hW : IsClosed (W : Set E))
    (hlim : Tendsto f l (𝓝 x))
    (hmem : ∀ᶠ i in l, f i ∈ W) :
    x ∈ W := by
  exact limit_mem_of_eventually_mem_closed hW hlim hmem

end MovingSpaceFormal
