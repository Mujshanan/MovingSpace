import Mathlib.Analysis.InnerProductSpace.Projection
import CanonicalProjection

/-!
# Moving-space sensitivity residual identity

The discrete derivative is assumed to lie in the closed trial subspace.
The canonical projection then fixes that derivative, so the orthogonal
residual of the total error derivative is the negative orthogonal residual
of the continuous derivative (for the convention e' = y_h' - y').
-/

namespace MovingSpaceFormal

/--
If the discrete derivative belongs to the closed trial subspace, then
the orthogonal residual of e' = y_h' - y' is the negative residual
of y'. This is the fixed-subspace component of the moving-space
sensitivity identity.
-/
theorem moving_space_residual_identity
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [CompleteSpace E]
    (W : Submodule ℝ E) (hW : IsClosed (W : Set E))
    (yDiscretePrime yPrime : E) (hDiscrete : yDiscretePrime ∈ W) :
    (yDiscretePrime - yPrime) -
        (W.orthogonalProjection (yDiscretePrime - yPrime) : E) =
      - (yPrime - (W.orthogonalProjection yPrime : E)) := by
  letI : CompleteSpace W :=
    (completeSpace_coe_iff_isComplete).mpr hW.isComplete
  have hfix : (W.orthogonalProjection yDiscretePrime : E) = yDiscretePrime :=
    (W.orthogonalProjection_eq_self_iff).2 hDiscrete
  have hproj :
      (W.orthogonalProjection (yDiscretePrime - yPrime) : E) =
        yDiscretePrime - (W.orthogonalProjection yPrime : E) := by
    have hmap := congrArg (fun z : W => (z : E))
      (map_sub (W.orthogonalProjection) yDiscretePrime yPrime)
    simpa using hmap
  rw [hproj, hfix]
  abel

/--
The same identity expressed using the orthogonal-complement projection:
the component of e' orthogonal to W equals minus the component of y'
orthogonal to W.
-/
theorem moving_space_orthogonal_component_identity
    {E : Type*} [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    [CompleteSpace E]
    (W : Submodule ℝ E) (hW : IsClosed (W : Set E))
    (yDiscretePrime yPrime : E) (hDiscrete : yDiscretePrime ∈ W) :
    (Wᗮ.orthogonalProjection (yDiscretePrime - yPrime) : E) =
      - (Wᗮ.orthogonalProjection yPrime : E) := by
  letI : CompleteSpace W :=
    (completeSpace_coe_iff_isComplete).mpr hW.isComplete
  haveI : W.HasOrthogonalProjection := inferInstance
  haveI : Wᗮ.HasOrthogonalProjection := inferInstance
  rw [W.orthogonalProjection_orthogonal_val, W.orthogonalProjection_orthogonal_val]
  exact moving_space_residual_identity W hW yDiscretePrime yPrime hDiscrete

end MovingSpaceFormal
