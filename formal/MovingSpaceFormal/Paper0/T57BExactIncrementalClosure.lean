import Mathlib

/-!
# P0-T57B: exact incremental closure under an unchanged boundary

This file proves the global/local fixed-point equivalence needed by an
incremental positive inference engine. The affected region may contain cycles:
its local solver must return the least fixed point of the restricted operator.
The theorem itself is independent of the chosen SCC algorithm.
-/

namespace MovingSpaceFormal.Paper0.T57B

/-- A least fixed point, stated without choosing a particular iteration algorithm. -/
def IsLeastFixedPoint {α : Type*} (F : Set α → Set α) (X : Set α) : Prop :=
  F X = X ∧ ∀ Y, F Y = Y → X ⊆ Y

/-- The local operator recomputes only inside region, holding boundary fixed outside it. -/
def localOperator {α : Type*} (F : Set α → Set α)
    (region boundary : Set α) (local : Set α) : Set α :=
  F (boundary ∪ local) ∩ region

/--
Exact incremental closure theorem.

Assumptions:
* global is the least fixed point of the full post-update operator.
* boundary is exactly the part of global outside region.
* local is the least fixed point of the restricted operator with that
  boundary held fixed.
* For every admissible local valuation, the full operator leaves the
  external boundary exactly equal to boundary.

Conclusion: assembling the unchanged boundary and locally recomputed region
is exactly the global least fixed point.

The theorem does not itself construct SCCs or prove a particular SCC solver
computes local; that algorithmic obligation is deliberately separate.
-/
theorem exact_incremental_closure
    {α : Type*}
    (F : Set α → Set α)
    (region boundary global local : Set α)
    (hGlobal : IsLeastFixedPoint F global)
    (hBoundary : global \ region = boundary)
    (hLocalRegion : local ⊆ region)
    (hOutside : ∀ W, W ⊆ region →
      F (boundary ∪ W) \ region = boundary)
    (hLocal : IsLeastFixedPoint (localOperator F region boundary) local) :
    boundary ∪ local = global := by
  have hReferenceLocal :
      localOperator F region boundary (global ∩ region) =
        global ∩ region := by
    have hPatch : boundary ∪ (global ∩ region) = global := by
      ext a
      constructor
      · intro ha
        rcases ha with ha | ha
        · have ha' : a ∈ global \ region := by
            rw [hBoundary]
            exact ha
          exact ha'.1
        · exact ha.1
      · intro ha
        by_cases hIn : a ∈ region
        · exact Or.inr ⟨ha, hIn⟩
        · have ha' : a ∈ global \ region := ⟨ha, hIn⟩
          exact Or.inl (by rw [← hBoundary]; exact ha')
    unfold localOperator
    rw [hPatch, hGlobal.1]
  have hLocalLe : local ⊆ global ∩ region :=
    hLocal.2 (global ∩ region) hReferenceLocal
  have hAssembledFixed : F (boundary ∪ local) = boundary ∪ local := by
    have hInside :
        F (boundary ∪ local) ∩ region = local := hLocal.1
    have hOutsidePart :
        F (boundary ∪ local) \ region = boundary :=
      hOutside local hLocalRegion
    have hDecomp :
        F (boundary ∪ local) =
          (F (boundary ∪ local) ∩ region) ∪
            (F (boundary ∪ local) \ region) := by
      ext a
      by_cases ha : a ∈ region <;> simp [ha]
    rw [hDecomp, hInside, hOutsidePart, Set.union_comm]
  have hGlobalLe : global ⊆ boundary ∪ local :=
    hGlobal.2 (boundary ∪ local) hAssembledFixed
  have hBoundaryLe : boundary ⊆ global := by
    intro a ha
    have ha' : a ∈ global \ region := by
      rw [hBoundary]
      exact ha
    exact ha'.1
  have hLocalLeGlobal : local ⊆ global := fun a ha => (hLocalLe ha).1
  exact Set.Subset.antisymm hGlobalLe
    (Set.union_subset hBoundaryLe hLocalLeGlobal)

end MovingSpaceFormal.Paper0.T57B
