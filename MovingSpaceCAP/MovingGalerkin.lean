import Mathlib

/-!
# CAP theorem 1: differentiated finite-dimensional Galerkin system

This file develops the finite-dimensional derivative identities in two layers:
square-matrix algebra lemmas and componentwise finite-sum lemmas for the
rectangular moving-Galerkin operator, reduced load, and reconstructed state.

The assembled reduced-coordinate theorem still assumes differentiability of
the reduced coordinates. The local invertibility and solution-map
differentiability argument remains a separate formalization obligation.
No PDE regularity, numerical assembly correctness, or floating-point claims
are made here.
-/

namespace MovingSpaceCAP

abbrev Mat (n : ℕ) := Matrix (Fin n) (Fin n) ℝ

/-- Differentiate a pointwise square-matrix equation K(t) * q(t) = r(t). -/
theorem differentiated_matrix_system
    {n : ℕ}
    (K q r : ℝ → Mat n)
    (Kdot qdot rdot : Mat n)
    (t₀ : ℝ)
    (hK : HasDerivAt K Kdot t₀)
    (hq : HasDerivAt q qdot t₀)
    (hr : HasDerivAt r rdot t₀)
    (heq : ∀ t, K t * q t = r t) :
    Kdot * q t₀ + K t₀ * qdot = rdot := by
  have hprod :
      HasDerivAt (fun t => K t * q t)
        (Kdot * q t₀ + K t₀ * qdot) t₀ := hK.mul hq
  have hfun : (fun t => K t * q t) = r := funext heq
  rw [hfun] at hprod
  exact hprod.unique hr

/-- Product rule for a three-factor square-matrix product. -/
theorem differentiated_triple_product
    {n : ℕ}
    (W A V : ℝ → Mat n)
    (Wdot Adot Vdot : Mat n)
    (t₀ : ℝ)
    (hW : HasDerivAt W Wdot t₀)
    (hA : HasDerivAt A Adot t₀)
    (hV : HasDerivAt V Vdot t₀) :
    HasDerivAt (fun t => W t * A t * V t)
      (Wdot * A t₀ * V t₀ +
       W t₀ * Adot * V t₀ +
       W t₀ * A t₀ * Vdot) t₀ := by
  have hWA := hW.mul hA
  have hWAV := hWA.mul hV
  convert hWAV using 1 <;> simp [mul_assoc, add_mul, mul_add, add_assoc]

/-- Product rule for the reduced-load algebraic pattern. -/
theorem differentiated_reduced_load
    {n : ℕ}
    (W f A g : ℝ → Mat n)
    (Wdot fdot Adot gdot : Mat n)
    (t₀ : ℝ)
    (hW : HasDerivAt W Wdot t₀)
    (hf : HasDerivAt f fdot t₀)
    (hA : HasDerivAt A Adot t₀)
    (hg : HasDerivAt g gdot t₀) :
    HasDerivAt (fun t => W t * (f t - A t * g t))
      (Wdot * (f t₀ - A t₀ * g t₀) +
       W t₀ * (fdot - Adot * g t₀ - A t₀ * gdot)) t₀ := by
  have hAg := hA.mul hg
  have hinner := hf.sub hAg
  have houter := hW.mul hinner
  convert houter using 1 <;> simp [mul_assoc, sub_mul, mul_sub, add_assoc]

/-- Product rule for the reconstructed-state algebraic pattern. -/
theorem differentiated_reconstructed_state
    {n : ℕ}
    (g V q : ℝ → Mat n)
    (gdot Vdot qdot : Mat n)
    (t₀ : ℝ)
    (hg : HasDerivAt g gdot t₀)
    (hV : HasDerivAt V Vdot t₀)
    (hq : HasDerivAt q qdot t₀) :
    HasDerivAt (fun t => g t + V t * q t)
      (gdot + Vdot * q t₀ + V t₀ * qdot) t₀ := by
  have hVq := hV.mul hq
  have hsum := hg.add hVq
  convert hsum using 1 <;> simp [add_assoc]

/-- Matrix action on a vector, expanded as a finite coordinate sum. -/
def matrixAction {n : ℕ}
    (K : Matrix (Fin n) (Fin n) ℝ)
    (q : Fin n → ℝ) (i : Fin n) : ℝ :=
  ∑ j : Fin n, K i j * q j

/--
Componentwise derivative of a matrix-vector action. Derivatives are assumed
entrywise, so this lemma does not rely on a rectangular matrix multiplication
instance or a normed-algebra product rule.
-/
theorem differentiated_matrix_action_component
    {n : ℕ}
    (K Kdot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (q qdot : ℝ → Fin n → ℝ)
    (t₀ : ℝ) (i : Fin n)
    (hK : ∀ a b, HasDerivAt (fun t => K t a b) (Kdot t₀ a b) t₀)
    (hq : ∀ b, HasDerivAt (fun t => q t b) (qdot t₀ b) t₀) :
    HasDerivAt (fun t => matrixAction (K t) (q t) i)
      (∑ j : Fin n,
        (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j)) t₀ := by
  have hterms :
      ∀ j ∈ Finset.univ,
        HasDerivAt (fun t => K t i j * q t j)
          (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j) t₀ := by
    intro j hj
    exact (hK i j).mul (hq j)
  have hsum := HasDerivAt.fun_sum hterms
  simpa [matrixAction] using hsum

/--
Differentiate K(t) q(t) = r(t) component by component. This is the
producer-shaped finite-dimensional vector identity, expressed through the
finite-sum definition of matrix action.
-/
theorem differentiated_vector_system_component
    {n : ℕ}
    (K Kdot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (q qdot r rdot : ℝ → Fin n → ℝ)
    (t₀ : ℝ) (i : Fin n)
    (hK : ∀ a b, HasDerivAt (fun t => K t a b) (Kdot t₀ a b) t₀)
    (hq : ∀ b, HasDerivAt (fun t => q t b) (qdot t₀ b) t₀)
    (hr : HasDerivAt (fun t => r t i) (rdot t₀ i) t₀)
    (heq : ∀ t a, matrixAction (K t) (q t) a = r t a) :
    (∑ j : Fin n,
      (Kdot t₀ i j * q t₀ j + K t₀ i j * qdot t₀ j)) =
        rdot t₀ i := by
  have hsys := differentiated_matrix_action_component K Kdot q qdot t₀ i hK hq
  have hfun :
      (fun t => matrixAction (K t) (q t) i) = (fun t => r t i) :=
    funext fun t => heq t i
  rw [hfun] at hsys
  exact hsys.unique hr



/-- Entry of the rectangular reduced operator W A V. -/
def reducedOperatorEntry {m n : ℕ}
    (W : Matrix (Fin m) (Fin n) ℝ)
    (A : Matrix (Fin n) (Fin n) ℝ)
    (V : Matrix (Fin n) (Fin m) ℝ)
    (i l : Fin m) : ℝ :=
  ∑ j : Fin n, W i j * (∑ k : Fin n, A j k * V k l)

/-- Entrywise derivative of a transpose is the transpose of the entrywise derivative. -/
theorem differentiated_transpose_entry
    {m n : ℕ}
    (V Vdot : ℝ → Matrix (Fin n) (Fin m) ℝ)
    (t₀ : ℝ) (i : Fin m) (j : Fin n)
    (hV : HasDerivAt (fun t => V t j i) (Vdot t₀ j i) t₀) :
    HasDerivAt (fun t => (V t).transpose i j)
      (Vdot t₀ j i) t₀ := by
  simpa using hV

/--
Differentiate each entry of the rectangular reduced operator W A V.
The result is written as nested finite sums, so all matrix dimensions remain
explicit and every scalar product rule is performed in ℝ.
-/
theorem differentiated_reduced_operator_entry
    {m n : ℕ}
    (W Wdot : ℝ → Matrix (Fin m) (Fin n) ℝ)
    (A Adot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (V Vdot : ℝ → Matrix (Fin n) (Fin m) ℝ)
    (t₀ : ℝ) (i l : Fin m)
    (hW : ∀ a b, HasDerivAt (fun t => W t a b) (Wdot t₀ a b) t₀)
    (hA : ∀ a b, HasDerivAt (fun t => A t a b) (Adot t₀ a b) t₀)
    (hV : ∀ a b, HasDerivAt (fun t => V t a b) (Vdot t₀ a b) t₀) :
    HasDerivAt (fun t => reducedOperatorEntry (W t) (A t) (V t) i l)
      (∑ j : Fin n,
        (Wdot t₀ i j * (∑ k : Fin n, A t₀ j k * V t₀ k l) +
         W t₀ i j * (∑ k : Fin n,
           (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l)))) t₀ := by
  have hinner :
      ∀ j ∈ Finset.univ,
        HasDerivAt
          (fun t => ∑ k : Fin n, A t j k * V t k l)
          (∑ k : Fin n,
            (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l)) t₀ := by
    intro j hj
    have hterms :
        ∀ k ∈ Finset.univ,
          HasDerivAt (fun t => A t j k * V t k l)
            (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l) t₀ := by
      intro k hk
      exact (hA j k).mul (hV k l)
    exact HasDerivAt.fun_sum hterms
  have houter :
      ∀ j ∈ Finset.univ,
        HasDerivAt
          (fun t => W t i j * (∑ k : Fin n, A t j k * V t k l))
          (Wdot t₀ i j * (∑ k : Fin n, A t₀ j k * V t₀ k l) +
           W t₀ i j * (∑ k : Fin n,
             (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l))) t₀ := by
    intro j hj
    exact (hW i j).mul (hinner j hj)
  have hsum := HasDerivAt.fun_sum houter
  simpa [reducedOperatorEntry] using hsum

/-- Entry of the rectangular reduced load W(f - A g). -/
def reducedLoadEntry {m n : ℕ}
    (W : Matrix (Fin m) (Fin n) ℝ)
    (A : Matrix (Fin n) (Fin n) ℝ)
    (f g : Fin n → ℝ)
    (i : Fin m) : ℝ :=
  ∑ j : Fin n, W i j * (f j - ∑ k : Fin n, A j k * g k)

/--
Differentiate each coordinate of the rectangular reduced load W(f - A g),
using finite scalar sums.
-/
theorem differentiated_reduced_load_entry
    {m n : ℕ}
    (W Wdot : ℝ → Matrix (Fin m) (Fin n) ℝ)
    (A Adot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (f fdot g gdot : ℝ → Fin n → ℝ)
    (t₀ : ℝ) (i : Fin m)
    (hW : ∀ a b, HasDerivAt (fun t => W t a b) (Wdot t₀ a b) t₀)
    (hA : ∀ a b, HasDerivAt (fun t => A t a b) (Adot t₀ a b) t₀)
    (hf : ∀ a, HasDerivAt (fun t => f t a) (fdot t₀ a) t₀)
    (hg : ∀ a, HasDerivAt (fun t => g t a) (gdot t₀ a) t₀) :
    HasDerivAt (fun t => reducedLoadEntry (W t) (A t) (f t) (g t) i)
      (∑ j : Fin n,
        (Wdot t₀ i j * (f t₀ j - ∑ k : Fin n, A t₀ j k * g t₀ k) +
         W t₀ i j * (fdot t₀ j -
           ∑ k : Fin n,
             (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k)))) t₀ := by
  have hAg :
      ∀ j ∈ Finset.univ,
        HasDerivAt
          (fun t => ∑ k : Fin n, A t j k * g t k)
          (∑ k : Fin n,
            (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k)) t₀ := by
    intro j hj
    have hterms :
        ∀ k ∈ Finset.univ,
          HasDerivAt (fun t => A t j k * g t k)
            (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k) t₀ := by
      intro k hk
      exact (hA j k).mul (hg k)
    exact HasDerivAt.fun_sum hterms
  have hinner :
      ∀ j ∈ Finset.univ,
        HasDerivAt
          (fun t => f t j - ∑ k : Fin n, A t j k * g t k)
          (fdot t₀ j -
           ∑ k : Fin n,
             (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k)) t₀ := by
    intro j hj
    exact (hf j).sub (hAg j hj)
  have houter :
      ∀ j ∈ Finset.univ,
        HasDerivAt
          (fun t => W t i j *
            (f t j - ∑ k : Fin n, A t j k * g t k))
          (Wdot t₀ i j *
            (f t₀ j - ∑ k : Fin n, A t₀ j k * g t₀ k) +
           W t₀ i j *
            (fdot t₀ j -
             ∑ k : Fin n,
               (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k))) t₀ := by
    intro j hj
    exact (hW i j).mul (hinner j hj)
  have hsum := HasDerivAt.fun_sum houter
  simpa [reducedLoadEntry] using hsum

/-- Entrywise derivative of the reconstructed state g + V q. -/
theorem differentiated_reconstructed_state_entry
    {m n : ℕ}
    (g gdot : ℝ → Fin n → ℝ)
    (V Vdot : ℝ → Matrix (Fin n) (Fin m) ℝ)
    (q qdot : ℝ → Fin m → ℝ)
    (t₀ : ℝ) (i : Fin n)
    (hg : HasDerivAt (fun t => g t i) (gdot t₀ i) t₀)
    (hV : ∀ a b, HasDerivAt (fun t => V t a b) (Vdot t₀ a b) t₀)
    (hq : ∀ b, HasDerivAt (fun t => q t b) (qdot t₀ b) t₀) :
    HasDerivAt
      (fun t => g t i + ∑ j : Fin m, V t i j * q t j)
      (gdot t₀ i + ∑ j : Fin m,
        (Vdot t₀ i j * q t₀ j + V t₀ i j * qdot t₀ j)) t₀ := by
  have hterms :
      ∀ j ∈ Finset.univ,
        HasDerivAt (fun t => V t i j * q t j)
          (Vdot t₀ i j * q t₀ j + V t₀ i j * qdot t₀ j) t₀ := by
    intro j hj
    exact (hV i j).mul (hq j)
  have hsum := HasDerivAt.fun_sum hterms
  have htotal := hg.add hsum
  simpa using htotal

/-- The rectangular reduced matrix assembled entry by entry from W A V. -/
def reducedOperatorMatrix {m n : ℕ}
    (W : Matrix (Fin m) (Fin n) ℝ)
    (A : Matrix (Fin n) (Fin n) ℝ)
    (V : Matrix (Fin n) (Fin m) ℝ) : Matrix (Fin m) (Fin m) ℝ :=
  fun i l => reducedOperatorEntry W A V i l

/-- The rectangular reduced right-hand side assembled entry by entry. -/
def reducedLoadVector {m n : ℕ}
    (W : Matrix (Fin m) (Fin n) ℝ)
    (A : Matrix (Fin n) (Fin n) ℝ)
    (f g : Fin n → ℝ) : Fin m → ℝ :=
  fun i => reducedLoadEntry W A f g i

/--
Assembled reduced-coordinate sensitivity identity for a rectangular
moving-Galerkin system. The differentiability of q is an explicit hypothesis;
deriving it from invertibility of the reduced matrix is a subsequent theorem.
-/
theorem differentiated_reduced_coordinates
    {m n : ℕ}
    (W Wdot : ℝ → Matrix (Fin m) (Fin n) ℝ)
    (A Adot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (V Vdot : ℝ → Matrix (Fin n) (Fin m) ℝ)
    (f fdot g gdot : ℝ → Fin n → ℝ)
    (q qdot : ℝ → Fin m → ℝ)
    (t₀ : ℝ) (i : Fin m)
    (hW : ∀ a b, HasDerivAt (fun t => W t a b) (Wdot t₀ a b) t₀)
    (hA : ∀ a b, HasDerivAt (fun t => A t a b) (Adot t₀ a b) t₀)
    (hV : ∀ a b, HasDerivAt (fun t => V t a b) (Vdot t₀ a b) t₀)
    (hf : ∀ a, HasDerivAt (fun t => f t a) (fdot t₀ a) t₀)
    (hg : ∀ a, HasDerivAt (fun t => g t a) (gdot t₀ a) t₀)
    (hq : ∀ a, HasDerivAt (fun t => q t a) (qdot t₀ a) t₀)
    (heq : ∀ t a,
      matrixAction
        (reducedOperatorMatrix (W t) (A t) (V t)) (q t) a =
      reducedLoadVector (W t) (A t) (f t) (g t) a) :
    (∑ l : Fin m,
      ((∑ j : Fin n,
          (Wdot t₀ i j * (∑ k : Fin n, A t₀ j k * V t₀ k l) +
           W t₀ i j * (∑ k : Fin n,
             (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l)))) *
          q t₀ l +
       reducedOperatorEntry (W t₀) (A t₀) (V t₀) i l * qdot t₀ l)) =
      ∑ j : Fin n,
        (Wdot t₀ i j * (f t₀ j - ∑ k : Fin n, A t₀ j k * g t₀ k) +
         W t₀ i j * (fdot t₀ j -
           ∑ k : Fin n,
             (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k))) := by
  let K : ℝ → Matrix (Fin m) (Fin m) ℝ :=
    fun t => reducedOperatorMatrix (W t) (A t) (V t)
  let Kdot : ℝ → Matrix (Fin m) (Fin m) ℝ :=
    fun _ a l =>
      ∑ j : Fin n,
        (Wdot t₀ a j * (∑ k : Fin n, A t₀ j k * V t₀ k l) +
         W t₀ a j * (∑ k : Fin n,
           (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l)))
  let r : ℝ → Fin m → ℝ :=
    fun t => reducedLoadVector (W t) (A t) (f t) (g t)
  let rdot : ℝ → Fin m → ℝ :=
    fun _ a =>
      ∑ j : Fin n,
        (Wdot t₀ a j * (f t₀ j - ∑ k : Fin n, A t₀ j k * g t₀ k) +
         W t₀ a j * (fdot t₀ j -
           ∑ k : Fin n,
             (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k)))
  have hK : ∀ a b,
      HasDerivAt (fun t => K t a b) (Kdot t₀ a b) t₀ := by
    intro a b
    simpa [K, Kdot, reducedOperatorMatrix] using
      differentiated_reduced_operator_entry W Wdot A Adot V Vdot t₀ a b
        hW hA hV
  have hr : HasDerivAt (fun t => r t i) (rdot t₀ i) t₀ := by
    simpa [r, rdot, reducedLoadVector] using
      differentiated_reduced_load_entry W Wdot A Adot f fdot g gdot t₀ i
        hW hA hf hg
  have hsys := differentiated_vector_system_component
    K Kdot q qdot r rdot t₀ i hK hq hr heq
  simpa [K, Kdot, r, rdot, reducedOperatorMatrix, reducedLoadVector,
    reducedOperatorEntry, reducedLoadEntry] using hsys




/--
Galerkin specialization of the assembled reduced-coordinate identity:
the test basis is the transpose of the trial basis, W(t) = V(t)ᵀ.
This closes the transpose-to-rectangular interface without assuming a
separately supplied derivative for W.
-/
theorem differentiated_galerkin_reduced_coordinates
    {m n : ℕ}
    (V Vdot : ℝ → Matrix (Fin n) (Fin m) ℝ)
    (A Adot : ℝ → Matrix (Fin n) (Fin n) ℝ)
    (f fdot g gdot : ℝ → Fin n → ℝ)
    (q qdot : ℝ → Fin m → ℝ)
    (t₀ : ℝ) (i : Fin m)
    (hV : ∀ a b, HasDerivAt (fun t => V t a b) (Vdot t₀ a b) t₀)
    (hA : ∀ a b, HasDerivAt (fun t => A t a b) (Adot t₀ a b) t₀)
    (hf : ∀ a, HasDerivAt (fun t => f t a) (fdot t₀ a) t₀)
    (hg : ∀ a, HasDerivAt (fun t => g t a) (gdot t₀ a) t₀)
    (hq : ∀ a, HasDerivAt (fun t => q t a) (qdot t₀ a) t₀)
    (heq : ∀ t a,
      matrixAction
        (reducedOperatorMatrix (V t).transpose (A t) (V t)) (q t) a =
      reducedLoadVector (V t).transpose (A t) (f t) (g t) a) :
    (∑ l : Fin m,
      ((∑ j : Fin n,
          ((Vdot t₀).transpose i j *
            (∑ k : Fin n, A t₀ j k * V t₀ k l) +
           (V t₀).transpose i j *
            (∑ k : Fin n,
              (Adot t₀ j k * V t₀ k l + A t₀ j k * Vdot t₀ k l)))) *
          q t₀ l +
       reducedOperatorEntry (V t₀).transpose (A t₀) (V t₀) i l *
          qdot t₀ l)) =
      ∑ j : Fin n,
        ((Vdot t₀).transpose i j *
          (f t₀ j - ∑ k : Fin n, A t₀ j k * g t₀ k) +
         (V t₀).transpose i j *
          (fdot t₀ j -
            ∑ k : Fin n,
              (Adot t₀ j k * g t₀ k + A t₀ j k * gdot t₀ k))) := by
  let W : ℝ → Matrix (Fin m) (Fin n) ℝ := fun t => (V t).transpose
  let Wdot : ℝ → Matrix (Fin m) (Fin n) ℝ :=
    fun _ => (Vdot t₀).transpose
  have hW : ∀ a b,
      HasDerivAt (fun t => W t a b) (Wdot t₀ a b) t₀ := by
    intro a b
    simpa [W, Wdot] using
      (differentiated_transpose_entry V Vdot t₀ a b (hV b a))
  have hgalerkin := differentiated_reduced_coordinates
    W Wdot A Adot V Vdot f fdot g gdot q qdot t₀ i
    hW hA hV hf hg hq (by simpa [W] using heq)
  simpa [W, Wdot] using hgalerkin

end MovingSpaceCAP
