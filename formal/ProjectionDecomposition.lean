import Mathlib.Analysis.InnerProductSpace.Basic

/-!
# Orthogonal projection decomposition contract for PEDAT-V04A

This module packages the properties needed from the orthogonal projection
onto a closed trial-space submodule. It deliberately does not assert existence
of the projection or identify a concrete Mathlib projection operator.
Those facts must be supplied by the Hilbert-space projection theorem in the
chosen specialization.
-/

namespace MovingSpaceFormal

/-- A witness that x is decomposed into a trial-space part and an orthogonal
residual. The trial-space component is supplied explicitly. -/
structure OrthogonalDecomposition
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (W : Submodule ℝ E) (x p : E) where
  residual : E
  projection_mem : p ∈ W
  reconstruct : x = p + residual
  residual_orthogonal : ∀ w : E, w ∈ W → inner ℝ residual w = 0

/--
Construct the orthogonal decomposition certificate from a proposed
trial-space component and its orthogonality condition.
-/
theorem orthogonalDecomposition_of_residual
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (W : Submodule ℝ E) (x p : E)
    (hp : p ∈ W)
    (horth : ∀ w : E, w ∈ W → inner ℝ (x - p) w = 0) :
    OrthogonalDecomposition W x p := by
  refine
    { residual := x - p
      projection_mem := hp
      reconstruct := ?_
      residual_orthogonal := horth }
  abel

/-- The decomposition reconstructs the original vector. -/
theorem orthogonalDecomposition_reconstruct
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {W : Submodule ℝ E} {x p : E}
    (D : OrthogonalDecomposition W x p) :
    x = p + D.residual :=
  D.reconstruct

/-- The residual is orthogonal to every vector in the trial subspace. -/
theorem orthogonalDecomposition_residual_orthogonal
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    {W : Submodule ℝ E} {x p : E}
    (D : OrthogonalDecomposition W x p) :
    ∀ w : E, w ∈ W → inner ℝ D.residual w = 0 :=
  D.residual_orthogonal

end MovingSpaceFormal
