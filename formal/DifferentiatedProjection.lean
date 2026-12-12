import Mathlib.Analysis.InnerProductSpace.Basic

/-!
# Differentiated projection identities

The module records the pointwise consequences of differentiating
P(t)^2 = P(t) and x(t) = P(t)x(t). The derivative equations are
explicit premises; deriving them from `HasDerivAt` and the operator
product rule remains a separate analytic specialization.
-/

namespace MovingSpaceFormal

variable {E : Type*} [AddCommGroup E] [Module ℝ E]

/-- If x lies in the range of P, differentiated idempotence makes Pdot x normal. -/
theorem projection_derivative_on_range_is_normal
    (P Pdot : E →ₗ[ℝ] E) (x : E)
    (hPx : P x = x)
    (hderiv : Pdot (P x) + P (Pdot x) = Pdot x) :
    P (Pdot x) = 0 := by
  rw [hPx] at hderiv
  exact add_left_cancel hderiv

/-- Differentiated membership: x' = Pdot x + P x' implies (I-P)x' = Pdot x. -/
theorem differentiated_moving_membership
    (P Pdot : E →ₗ[ℝ] E) (x xPrime : E)
    (hpath : xPrime = Pdot x + P xPrime) :
    (LinearMap.id - P) xPrime = Pdot x := by
  change xPrime - P xPrime = Pdot x
  rw [hpath]
  abel

/-- Combined normal-velocity theorem from the two differentiated equations. -/
theorem moving_projection_normal_velocity
    (P Pdot : E →ₗ[ℝ] E) (x xPrime : E)
    (hPx : P x = x)
    (hderiv : Pdot (P x) + P (Pdot x) = Pdot x)
    (hpath : xPrime = Pdot x + P xPrime) :
    (LinearMap.id - P) xPrime = Pdot x ∧ P (Pdot x) = 0 := by
  constructor
  · exact differentiated_moving_membership P Pdot x xPrime hpath
  · exact projection_derivative_on_range_is_normal P Pdot x hPx hderiv

end MovingSpaceFormal
