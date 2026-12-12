import Mathlib.Analysis.InnerProductSpace.Basic

/-!
# Differentiated projection identities

This module separates two consequences of differentiating a family of
projections: the derivative of idempotence, and the differentiated
membership identity for a path lying in the moving range.
-/

namespace MovingSpaceFormal

variable {E : Type*} [AddCommGroup E] [Module ℝ E]

/-- Differentiating P(t)^2 = P(t) at the reference parameter. -/
theorem differentiated_projection_idempotence
    (P Pdot : E →ₗ[ℝ] E) (x : E)
    (hderiv : Pdot (P x) + P (Pdot x) = Pdot x) :
    Pdot (P x) + P (Pdot x) = Pdot x := hderiv

/-- For a state x in the range of P, the derivative Pdot x is normal
to the range as a consequence of differentiated idempotence. -/
theorem projection_derivative_on_range_is_normal
    (P Pdot : E →ₗ[ℝ] E) (x : E)
    (hPx : P x = x)
    (hderiv : Pdot (P x) + P (Pdot x) = Pdot x) :
    P (Pdot x) = 0 := by
  rw [hPx] at hderiv
  exact add_left_cancel hderiv

/-- Differentiating x(t) = P(t)x(t) gives the normal-velocity condition.
Here hpath is the product-rule identity x' = Pdot x + P x'. -/
theorem differentiated_moving_membership
    (P Pdot : E →ₗ[ℝ] E) (x xPrime : E)
    (hPx : P x = x)
    (hpath : xPrime = Pdot x + P xPrime) :
    (LinearMap.id - P) xPrime = Pdot x := by
  change xPrime - P xPrime = Pdot x
  rw [hpath]
  abel

/-- Combined theorem: differentiated membership and normality of the
velocity term follow from the differentiated projection/path equations. -/
theorem moving_projection_normal_velocity
    (P Pdot : E →ₗ[ℝ] E) (x xPrime : E)
    (hPx : P x = x)
    (hderiv : Pdot (P x) + P (Pdot x) = Pdot x)
    (hpath : xPrime = Pdot x + P xPrime) :
    (LinearMap.id - P) xPrime = Pdot x ∧ P (Pdot x) = 0 := by
  constructor
  · exact differentiated_moving_membership P Pdot x xPrime hPx hpath
  · exact projection_derivative_on_range_is_normal P Pdot x hPx hderiv

end MovingSpaceFormal
