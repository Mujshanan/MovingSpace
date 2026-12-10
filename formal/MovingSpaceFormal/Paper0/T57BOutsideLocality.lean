import Mathlib

namespace MovingSpaceFormal.Paper0.T57B

/--
If two inputs agree outside the affected region, their outputs also agree
outside it, then replacing the global fixed point's inside valuation by any
local valuation cannot change the outside output.
-/
theorem outside_boundary_invariant_of_locality
    {α : Type*}
    (F : Set α → Set α)
    (region boundary global W : Set α)
    (hGlobalFix : F global = global)
    (hBoundary : global \ region = boundary)
    (hW : W ⊆ region)
    (hLocality : ∀ X Y, X \ region = Y \ region →
      F X \ region = F Y \ region) :
    F (boundary ∪ W) \ region = boundary := by
  have hInputsAgree : (boundary ∪ W) \ region = global \ region := by
    ext a
    constructor
    · intro ha
      rcases ha with ⟨haUnion, haOutside⟩
      rcases haUnion with haBoundary | haW
      · rw [← hBoundary] at haBoundary
        exact ⟨haBoundary.1, haOutside⟩
      · exact False.elim (haOutside (hW haW))
    · intro ha
      have haBoundary : a ∈ boundary := by
        rw [hBoundary]
        exact ha
      exact ⟨Or.inl haBoundary, ha.2⟩
  calc
    F (boundary ∪ W) \ region = F global \ region :=
      hLocality (boundary ∪ W) global hInputsAgree
    _ = boundary := by rw [hGlobalFix, hBoundary]

end MovingSpaceFormal.Paper0.T57B
