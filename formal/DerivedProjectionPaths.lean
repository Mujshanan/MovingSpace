import AnalyticProductRules

/-!
# Deriving differentiated projection identities from path identities

This module removes the differentiated-equation premises from the algebraic
projection lemmas. It assumes strict differentiability of the operator and
state paths, then obtains the derivative equations by differentiating the
composite paths and using uniqueness of `HasDerivAt`.
-/

namespace MovingSpaceFormal

variable {E : Type*}
  [NormedAddCommGroup E] [NormedSpace ℝ E]

/--
Differentiate pointwise idempotence `P(s) ∘ P(s) = P(s)`.
The conclusion is the operator identity `P' P + P P' = P'`.
-/
theorem derive_differentiated_idempotence
    (P : ℝ → E →L[ℝ] E) (P' : E →L[ℝ] E) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hid : ∀ s, P s ∘L P s = P s) :
    P' ∘L P t + P t ∘L P' = P' := by
  have hcomp := deriv_clm_comp P P P' P' t hP hP
  have hEq : (fun s => P s ∘L P s) =ᶠ[nhds t] P :=
    Filter.Eventually.of_forall hid
  have hsame := hcomp.congr_of_eventuallyEq hEq
  exact hsame.unique hP.hasDerivAt

/--
Differentiate moving membership `u(s) = P(s)(u(s))`.
The conclusion is `u' = P'(t)(u(t)) + P(t)u'`.
-/
theorem derive_differentiated_moving_membership
    (P : ℝ → E →L[ℝ] E) (u : ℝ → E)
    (P' : E →L[ℝ] E) (u' : E) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hu : HasStrictDerivAt u u' t)
    (hmem : ∀ s, u s = P s (u s)) :
    u' = P' (u t) + P t u' := by
  have happ := deriv_clm_apply P u P' u' t hP hu
  have hEq : (fun s => P s (u s)) =ᶠ[nhds t] u :=
    Filter.Eventually.of_forall (fun s => (hmem s).symm)
  have hsame := happ.congr_of_eventuallyEq hEq
  exact (hsame.unique hu.hasDerivAt).symm

end MovingSpaceFormal
