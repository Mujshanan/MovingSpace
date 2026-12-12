import Mathlib.Analysis.InnerProductSpace.Basic

/-!
# Normal velocity for a moving trial space

This module isolates the kinematic identity obtained by differentiating
membership in a moving range. The differentiated-membership condition is
an explicit premise here; deriving it from a differentiable path of
projections is a subsequent analytic obligation.
-/

namespace MovingSpaceFormal

variable {E : Type*} [AddCommGroup E] [Module ℝ E]

/-- The normal-velocity contribution induced by the derivative of a
projection path, evaluated at a discrete state. -/
def normalVelocity (Pdot : E →ₗ[ℝ] E) (x : E) : E := Pdot x

/--
Moving-space error identity.

P is the reference projection and Pdot x is the normal velocity
of the moving trial space at the discrete state x.
The premise hkin is the differentiated membership condition
(I - P) x' = Pdot x.

For e' = x' - y', the identity is
(I - P)e' = N(x) - (I - P)y'.
-/
theorem moving_subspace_error_identity
    (P Pdot : E →ₗ[ℝ] E) (x xPrime yPrime : E)
    (hkin : (LinearMap.id - P) xPrime = normalVelocity Pdot x) :
    (LinearMap.id - P) (xPrime - yPrime) =
      normalVelocity Pdot x - (LinearMap.id - P) yPrime := by
  rw [map_sub, hkin]

/--
Zero-normal-velocity specialization. If the discrete path has no
normal velocity at the reference point, the error derivative's
orthogonal residual is the negative residual of the continuous derivative.
-/
theorem fixed_space_error_identity
    (P : E →ₗ[ℝ] E) (xPrime yPrime : E)
    (hkin : (LinearMap.id - P) xPrime = 0) :
    (LinearMap.id - P) (xPrime - yPrime) =
      - (LinearMap.id - P) yPrime := by
  rw [map_sub, hkin, zero_sub]

end MovingSpaceFormal
