import GacfDc.CSSG

/-!
# CSSG regression examples

Concrete checks for the exact scalar enclosure and a one-dimensional
preconditioned operator certificate. These are executable Lean examples,
not substitutes for the general theorems in CSSG.lean.
-/

namespace GacfDc.CSSG.Examples

/-- A concrete scalar problem: 2 u* = 6, with approximation 2. -/
theorem scalar_example_encloses_solution :
    InBracket 3 1 3 := by
  have h := scalar_residual_enclosure
    (K := (2 : ℝ)) (f := 6) (uStar := 3) (uHat := 2)
    (by norm_num) (by norm_num)
  norm_num [InBracket] at h ⊢

/-- The one-dimensional maps K = 2I and L = (1/2)I. -/
def doubleMap : ℝ →L[ℝ] ℝ :=
  (2 : ℝ) • ContinuousLinearMap.id ℝ ℝ

def halfMap : ℝ →L[ℝ] ℝ :=
  (1 / 2 : ℝ) • ContinuousLinearMap.id ℝ ℝ

/-- For K = 2I and L = I/2, the contraction defect is exactly zero,
so the abstract CSSG theorem gives the corresponding residual bound. -/
theorem one_dimensional_operator_example
    (f uStar uHat : ℝ)
    (hEq : doubleMap uStar = f) :
    ‖uStar - uHat‖ ≤ ‖halfMap (f - doubleMap uHat)‖ := by
  apply operator_contraction_error_bound
    doubleMap halfMap f uStar uHat 0 hEq
  · norm_num
  · have hComp : halfMap.comp doubleMap =
        ContinuousLinearMap.id ℝ ℝ := by
      ext x
      simp [halfMap, doubleMap]
    rw [hComp]
    simp

end GacfDc.CSSG.Examples
