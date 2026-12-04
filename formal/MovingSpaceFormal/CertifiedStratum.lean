import Mathlib

/-!
# Certified admissibility stratum: convexity and path-connectedness

The quadratic-form formulation is the Loewner-order formulation:
for symmetric stiffness operators, A ⪰ B iff
vᵀ A v ≥ vᵀ B v for every vector v.
-/

namespace MovingSpaceFormal

open Set

variable {V : Type*} [AddCommGroup V] [Module ℝ V]
variable {n : ℕ}

def CertifiedStratum
    (Egeom : Set V)
    (energy : V → (Fin n → ℝ) → ℝ)
    (mSafe : ℝ) : Set V :=
  {θ | θ ∈ Egeom ∧
    ∀ v : Fin n → ℝ,
      mSafe * (∑ i : Fin n, (v i) ^ 2) ≤ energy θ v}

def QuadraticFormConcave
    (Egeom : Set V)
    (energy : V → (Fin n → ℝ) → ℝ) : Prop :=
  ∀ x, x ∈ Egeom →
    ∀ y, y ∈ Egeom →
      ∀ t : ℝ, t ∈ Icc (0 : ℝ) 1 →
        ∀ v : Fin n → ℝ,
          energy ((1 - t) • x + t • y) v ≥
            (1 - t) * energy x v + t * energy y v

theorem certifiedStratum_convex
    (Egeom : Set V)
    (energy : V → (Fin n → ℝ) → ℝ)
    (mSafe : ℝ)
    (hgeom : Convex ℝ Egeom)
    (hconcave : QuadraticFormConcave Egeom energy) :
    Convex ℝ (CertifiedStratum Egeom energy mSafe) := by
  intro x hx y hy a b ha hb hab
  have hb_le_one : b ≤ 1 := by linarith
  have ht : b ∈ Icc (0 : ℝ) 1 := ⟨hb, hb_le_one⟩
  have ha_eq : 1 - b = a := by linarith
  have hgeom_segment : a • x + b • y ∈ Egeom :=
    hgeom hx.1 hy.1 ha hb hab
  refine ⟨hgeom_segment, ?_⟩
  intro v
  have hconc := hconcave x hx.1 y hy.1 b ht v
  rw [ha_eq] at hconc
  have hx_bound := hx.2 v
  have hy_bound := hy.2 v
  have hxa := mul_le_mul_of_nonneg_left hx_bound ha
  have hyb := mul_le_mul_of_nonneg_left hy_bound hb
  have hweighted :
      mSafe * (∑ i : Fin n, (v i) ^ 2) ≤
        a * energy x v + b * energy y v := by
    calc
      mSafe * (∑ i : Fin n, (v i) ^ 2) =
          a * (mSafe * (∑ i : Fin n, (v i) ^ 2)) +
          b * (mSafe * (∑ i : Fin n, (v i) ^ 2)) := by
            rw [← add_mul, hab, one_mul]
      _ ≤ a * energy x v + b * energy y v := add_le_add hxa hyb
  exact le_trans hweighted (le_of_ge hconc)

theorem certifiedStratum_isPathConnected
    (Egeom : Set V)
    (energy : V → (Fin n → ℝ) → ℝ)
    (mSafe : ℝ)
    (hgeom : Convex ℝ Egeom)
    (hconcave : QuadraticFormConcave Egeom energy)
    (hne : (CertifiedStratum Egeom energy mSafe).Nonempty) :
    IsPathConnected (CertifiedStratum Egeom energy mSafe) :=
  (certifiedStratum_convex Egeom energy mSafe hgeom hconcave).isPathConnected hne

end MovingSpaceFormal
