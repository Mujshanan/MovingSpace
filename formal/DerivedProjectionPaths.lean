import AnalyticProductRules
import NormalVelocity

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

/--
Derive the moving-space error identity directly from differentiable path
identities. The first path is the discrete state u(s), constrained to the
range of P(s); y' is the derivative of the continuous state.

This removes the independently assumed kinematic condition from
`moving_subspace_error_identity`.
-/
theorem derive_moving_subspace_error_identity
    (P : ℝ → E →L[ℝ] E) (u : ℝ → E)
    (P' : E →L[ℝ] E) (u' y' : E) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hu : HasStrictDerivAt u u' t)
    (hmem : ∀ s, u s = P s (u s)) :
    (LinearMap.id - (P t).toLinearMap) (u' - y') =
      normalVelocity (P'.toLinearMap) (u t) -
        (LinearMap.id - (P t).toLinearMap) y' := by
  have hmove : u' = P' (u t) + P t u' :=
    derive_differentiated_moving_membership P u P' u' t hP hu hmem
  have hkin :
      (LinearMap.id - (P t).toLinearMap) u' =
        normalVelocity (P'.toLinearMap) (u t) := by
    change u' - P t u' = P' (u t)
    rw [hmove]
    abel
  exact moving_subspace_error_identity
    (P t).toLinearMap P'.toLinearMap (u t) u' y' hkin

/--
If x belongs to the reference range of P, differentiated idempotence
forces the velocity P' x into the kernel of P.
-/
theorem derive_projection_velocity_is_normal
    (P : ℝ → E →L[ℝ] E) (P' : E →L[ℝ] E) (t : ℝ) (x : E)
    (hP : HasStrictDerivAt P P' t)
    (hid : ∀ s, P s ∘L P s = P s)
    (hPx : P t x = x) :
    P t (P' x) = 0 := by
  have hop := derive_differentiated_idempotence P P' t hP hid
  have hpoint : P' (P t x) + P t (P' x) = P' x :=
    congrFun (congrArg (fun L : E →L[ℝ] E => L x) hop)
  rw [hPx] at hpoint
  exact add_left_cancel hpoint

end MovingSpaceFormal
