import GacfDc.CSSG

/-!
# Finite-dimensional diagonal positive-definite CSSG certificate

This module specializes the scalar residual enclosure to a finite family
of independent coordinates governed by a positive diagonal stiffness
matrix. The result is coordinatewise; it is not an induced Euclidean
operator-norm estimate for a general SPD matrix.
-/

namespace GacfDc.CSSG

/-- Coordinatewise sound enclosure for a finite-dimensional vector. -/
def DiagonalEnclosure {n : ℕ}
    (uStar uHat radius : Fin n → ℝ) : Prop :=
  ∀ i, InBracket (uStar i) (uHat i - radius i) (uHat i + radius i)

/-- Exact coordinatewise residual/error identity for a positive diagonal
stiffness matrix. The diagonal entries are strictly positive. -/
theorem diagonal_spd_residual_error_eq {n : ℕ}
    (d f uStar uHat : Fin n → ℝ)
    (hPositive : ∀ i, 0 < d i)
    (hEquation : ∀ i, d i * uStar i = f i) :
    ∀ i, |uStar i - uHat i| =
      |f i - d i * uHat i| / d i := by
  intro i
  exact scalar_residual_error_eq (d i) (f i) (uStar i) (uHat i)
    (hPositive i) (hEquation i)

/-- Diagonal SPD residual enclosure: each coordinate has the exact
scalar radius |fᵢ - dᵢ ûᵢ| / dᵢ. This is a finite-dimensional,
coordinatewise certificate. -/
theorem diagonal_spd_residual_enclosure {n : ℕ}
    (d f uStar uHat : Fin n → ℝ)
    (hPositive : ∀ i, 0 < d i)
    (hEquation : ∀ i, d i * uStar i = f i) :
    DiagonalEnclosure uStar uHat
      (fun i => |f i - d i * uHat i| / d i) := by
  intro i
  exact scalar_residual_enclosure (d i) (f i) (uStar i) (uHat i)
    (hPositive i) (hEquation i)

end GacfDc.CSSG

namespace GacfDc.CSSG.Examples

/-- A two-coordinate diagonal SPD example with diagonal entries 2 and 4.
The exact solution is (3, 2), the approximation is (2, 1), and both
coordinatewise residual radii are 1. -/
theorem diagonal_two_coordinate_example :
    let d : Fin 2 → ℝ := fun i => if i.val = 0 then 2 else 4
    let f : Fin 2 → ℝ := fun i => if i.val = 0 then 6 else 8
    let uStar : Fin 2 → ℝ := fun i => if i.val = 0 then 3 else 2
    let uHat : Fin 2 → ℝ := fun i => if i.val = 0 then 2 else 1
    DiagonalEnclosure uStar uHat (fun _ => 1) := by
  dsimp [DiagonalEnclosure]
  intro i
  fin_cases i <;> norm_num

end GacfDc.CSSG.Examples
