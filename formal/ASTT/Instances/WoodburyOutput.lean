import Mathlib
import ASTT.Instances.WoodburyMatrix

/-!
# Woodbury output correction identity

This module carries the finite-dimensional Woodbury identity through
to a linear output.  It is an exact algebraic identity: it does not
yet provide operator-norm bounds or interval-certified numerical data.
-/

namespace ASTT.Instances.WoodburyOutput

open Matrix

variable {n m : Type*}
variable [Fintype n] [DecidableEq n]
variable [Fintype m] [DecidableEq m]
variable {𝕜 : Type*} [Field 𝕜]

/-- A scalar linear output represented as a 1-by-1 matrix. -/
def output (c q : Matrix n (Fin 1) 𝕜) : Matrix (Fin 1) (Fin 1) 𝕜 :=
  c.transpose * q

/-- The reduced-space expression for the output correction. -/
def reducedOutputCorrection
    (c : Matrix n (Fin 1) 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (Minv : Matrix m m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (f : Matrix n (Fin 1) 𝕜) :
    Matrix (Fin 1) (Fin 1) 𝕜 :=
  c.transpose * Ainv * B * Minv * C * D * Ainv * f

/-- The Woodbury candidate state satisfies the updated linear system
whenever the corresponding left-inverse identity has been established. -/
theorem candidate_state_solves
    (A : Matrix n n 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜)
    (f : Matrix n (Fin 1) 𝕜)
    (hInv :
      (A + B * C * D) *
        ASTT.Instances.WoodburyMatrix.candidate Ainv B C D Minv = 1) :
    (A + B * C * D) *
        (ASTT.Instances.WoodburyMatrix.candidate Ainv B C D Minv * f) = f := by
  rw [← mul_assoc, hInv]
  simp

/-- Exact output-correction identity for the Woodbury candidate:
the full-space output change equals the reduced-space correction.
No norm or numerical approximation is used in this identity. -/
theorem output_correction_identity
    (c : Matrix n (Fin 1) 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜)
    (f : Matrix n (Fin 1) 𝕜) :
    output c
        (ASTT.Instances.WoodburyMatrix.candidate Ainv B C D Minv * f) -
      output c (Ainv * f) =
        - reducedOutputCorrection c Ainv B Minv C D f := by
  simp [output, reducedOutputCorrection,
    ASTT.Instances.WoodburyMatrix.candidate]
  noncomm_ring

end ASTT.Instances.WoodburyOutput
