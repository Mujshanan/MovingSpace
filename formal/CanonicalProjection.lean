import Mathlib.Analysis.InnerProductSpace.Projection
import ProjectionDecomposition

/-!
# Canonical Hilbert projection decomposition for PEDAT-V04A

For a closed submodule of a complete real inner product space, Mathlib's
orthogonal projection supplies the decomposition certificate. This module
uses the canonical projection rather than assuming a projection witness.
-/

namespace MovingSpaceFormal

/-- The canonical orthogonal decomposition onto a closed subspace. -/
theorem canonical_orthogonal_decomposition
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [CompleteSpace E]
    (W : Submodule ℝ E) (hW : IsClosed (W : Set E)) (x : E) :
    OrthogonalDecomposition W x (W.orthogonalProjection x : E) := by
  letI : CompleteSpace W :=
    (completeSpace_coe_iff_isComplete).mpr hW.isComplete
  refine
    { residual := x - (W.orthogonalProjection x : E)
      projection_mem := (W.orthogonalProjection x).property
      reconstruct := ?_
      residual_orthogonal := ?_ }
  · abel
  · intro w hw
    exact W.orthogonalProjection_inner_eq_zero x w hw

/-- The canonical projection is the unique trial-space component whose
residual is orthogonal to the closed subspace. -/
theorem canonical_projection_unique
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [CompleteSpace E]
    (W : Submodule ℝ E) (hW : IsClosed (W : Set E))
    (x p : E) (hp : p ∈ W)
    (horth : ∀ w : E, w ∈ W → inner ℝ (x - p) w = 0) :
    (W.orthogonalProjection x : E) = p := by
  letI : CompleteSpace W :=
    (completeSpace_coe_iff_isComplete).mpr hW.isComplete
  exact W.eq_orthogonalProjection_of_mem_of_inner_eq_zero hp horth

end MovingSpaceFormal
