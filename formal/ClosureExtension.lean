import Mathlib.Topology.Separation
import Mathlib.Topology.Order.OrderClosed

/-!
# Closure extension lemmas for PEDAT-V04A

These lemmas isolate the topological step used to extend identities from a
possibly nonclosed trial space to its closure. They do not formalize the
operator differentiability or the complete PEDAT-V04A theorem.
-/

namespace MovingSpaceFormal

/-- Continuous scalar-valued identities extend from a set to its closure. -/
theorem eqOn_closure_of_continuous
    {X : Type*} [TopologicalSpace X]
    {s : Set X} {f g : X → ℝ}
    (hfg : Set.EqOn f g s)
    (hf : Continuous f)
    (hg : Continuous g) :
    Set.EqOn f g (closure s) := by
  exact hfg.closure hf hg

/--
A continuous second-slot section of a bilinear form that vanishes on the
trial space also vanishes on its closure.

The continuity hypothesis is explicit: in the PEDAT development it must be
derived from the boundedness of the derivative bilinear form, not assumed
without provenance.
-/
theorem bilinear_section_eq_zero_on_closure
    {X : Type*} [TopologicalSpace X]
    (b : X → X → ℝ) (u : X) (s : Set X)
    (hzero : ∀ v ∈ s, b u v = 0)
    (hb : Continuous fun v => b u v) :
    ∀ w ∈ closure s, b u w = 0 := by
  have hEq : Set.EqOn (fun v => b u v) (fun _ => (0 : ℝ)) s := by
    intro v hv
    exact hzero v hv
  have hClosure := eqOn_closure_of_continuous hEq hb continuous_const
  intro w hw
  exact hClosure hw

/--
Parameterized inequality transfer pattern for localized derivative bounds.
Both scalar expressions must be continuous in the test argument. Keeping
this as a separate lemma makes the continuity obligation visible.
-/
theorem inequality_on_closure_of_continuous
    {X : Type*} [TopologicalSpace X]
    {s : Set X} {f g : X → ℝ}
    (hfg : ∀ x ∈ s, f x ≤ g x)
    (hf : Continuous f)
    (hg : Continuous g) :
    ∀ x ∈ closure s, f x ≤ g x := by
  have hClosed : IsClosed {x : X | f x ≤ g x} := isClosed_le hf hg
  have hSubset : s ⊆ {x : X | f x ≤ g x} := by
    intro x hx
    exact hfg x hx
  have hClosure : closure s ⊆ {x : X | f x ≤ g x} :=
    closure_minimal hSubset hClosed
  intro x hx
  exact hClosure hx

end MovingSpaceFormal
