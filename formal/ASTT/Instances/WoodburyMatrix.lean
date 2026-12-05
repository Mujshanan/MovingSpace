import Mathlib

/-!
# Matrix Woodbury identity

This module proves the finite-dimensional, low-rank Woodbury identity
without assuming that the update matrix C is invertible.  The hypotheses
are stated using two-sided inverse witnesses for the reference operator
and the reduced interaction matrix.

The theorem is algebraic.  It does not itself certify coercivity, compute
matrix norms, or validate a structural finite-element assembly.
-/

namespace ASTT.Instances.WoodburyMatrix

open Matrix

variable {n m : Type*}
variable [Fintype n] [DecidableEq n]
variable [Fintype m] [DecidableEq m]
variable {𝕜 : Type*} [Field 𝕜]

/-- The Woodbury candidate for A + B*C*D, written without C⁻¹.
This form also permits singular or zero C. -/
def candidate
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜) : Matrix n n 𝕜 :=
  Ainv - Ainv * B * Minv * C * D * Ainv

/-- Reduced interaction matrix G = D*A⁻¹*B. -/
def interaction
    (D : Matrix m n 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜) : Matrix m m 𝕜 :=
  D * Ainv * B

/-- Left-inverse form of the Woodbury identity. -/
theorem woodbury_left_identity
    (A : Matrix n n 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜)
    (G M : Matrix m m 𝕜)
    (hA : A * Ainv = 1)
    (hG : D * Ainv * B = G)
    (hM : M = 1 + C * G)
    (hMinv : M * Minv = 1) :
    (A + B * C * D) * candidate Ainv B C D Minv = 1 := by
  have hExpand :
      (A + B * C * D) *
          (Ainv - Ainv * B * Minv * C * D * Ainv) =
        (A * Ainv + B * C * D * Ainv) -
          (A * Ainv * B * Minv * C * D * Ainv +
            B * C * (D * Ainv * B) * Minv * C * D * Ainv) := by
    noncomm_ring
  have hMinv' : (1 + C * G) * Minv = 1 := by
    rw [← hM]
    exact hMinv
  have hCancel :
      B * Minv * C * D * Ainv +
          B * C * G * Minv * C * D * Ainv =
        B * C * D * Ainv := by
    calc
      B * Minv * C * D * Ainv +
          B * C * G * Minv * C * D * Ainv =
        B * ((1 + C * G) * Minv) * C * D * Ainv := by
          noncomm_ring
      _ = B * C * D * Ainv := by
        rw [hMinv']
        noncomm_ring
  calc
    (A + B * C * D) * candidate Ainv B C D Minv =
        (A * Ainv + B * C * D * Ainv) -
          (A * Ainv * B * Minv * C * D * Ainv +
            B * C * (D * Ainv * B) * Minv * C * D * Ainv) := hExpand
    _ = (1 + B * C * D * Ainv) -
          (B * Minv * C * D * Ainv +
            B * C * G * Minv * C * D * Ainv) := by
          rw [hA, hG]
          simp
    _ = 1 := by
          rw [hCancel]
          noncomm_ring

/-- Right-inverse form of the Woodbury identity. -/
theorem woodbury_right_identity
    (A : Matrix n n 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜)
    (G M : Matrix m m 𝕜)
    (hA : Ainv * A = 1)
    (hG : D * Ainv * B = G)
    (hM : M = 1 + C * G)
    (hMinv : Minv * M = 1) :
    candidate Ainv B C D Minv * (A + B * C * D) = 1 := by
  have hExpand :
      (Ainv - Ainv * B * Minv * C * D * Ainv) *
          (A + B * C * D) =
        (Ainv * A + Ainv * B * C * D) -
          (Ainv * B * Minv * C * D * Ainv * A +
            Ainv * B * Minv * C * D * Ainv * B * C * D) := by
    noncomm_ring
  have hMinv' : Minv * (1 + C * G) = 1 := by
    rw [← hM]
    exact hMinv
  have hCancel :
      Ainv * B * Minv * C * D +
          Ainv * B * Minv * C * G * C * D =
        Ainv * B * C * D := by
    calc
      Ainv * B * Minv * C * D +
          Ainv * B * Minv * C * G * C * D =
        Ainv * B * Minv * (1 + C * G) * C * D := by
          noncomm_ring
      _ = Ainv * B * C * D := by
        rw [hMinv']
        noncomm_ring
  calc
    candidate Ainv B C D Minv * (A + B * C * D) =
        (Ainv * A + Ainv * B * C * D) -
          (Ainv * B * Minv * C * D * Ainv * A +
            Ainv * B * Minv * C * D * Ainv * B * C * D) := hExpand
    _ = (1 + Ainv * B * C * D) -
          (Ainv * B * Minv * C * D +
            Ainv * B * Minv * C * G * C * D) := by
          rw [hA, hG]
          simp
    _ = 1 := by
          rw [hCancel]
          noncomm_ring

/-- The usual two-sided inverse conclusion, combining the two identities. -/
theorem woodbury_two_sided_inverse
    (A : Matrix n n 𝕜)
    (Ainv : Matrix n n 𝕜)
    (B : Matrix n m 𝕜)
    (C : Matrix m m 𝕜)
    (D : Matrix m n 𝕜)
    (Minv : Matrix m m 𝕜)
    (G M : Matrix m m 𝕜)
    (hAL : A * Ainv = 1)
    (hAR : Ainv * A = 1)
    (hG : D * Ainv * B = G)
    (hM : M = 1 + C * G)
    (hML : M * Minv = 1)
    (hMR : Minv * M = 1) :
    (A + B * C * D) * candidate Ainv B C D Minv = 1 ∧
      candidate Ainv B C D Minv * (A + B * C * D) = 1 := by
  constructor
  · exact woodbury_left_identity A Ainv B C D Minv G M hAL hG hM hML
  · exact woodbury_right_identity A Ainv B C D Minv G M hAR hG hM hMR

end ASTT.Instances.WoodburyMatrix
