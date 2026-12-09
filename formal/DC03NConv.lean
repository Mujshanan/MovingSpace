import Mathlib

/-!
# DC-03N-Conv: bounded nonlinear envelope

This file is intentionally self-contained. It imports Mathlib only and
does not depend on the MovingSpace formalization.

The first formalization target is the bounded-domain envelope used to
convert the limsup recurrence into the nonlinear post-fixed-point
condition. The finite-network extraction theorem will be added in this
same file after this layer is checked.
-/

namespace DC03NConv

/-- The scalar residual sublevel set defining the bounded envelope. -/
def envelopeSet (R μ : ℝ) (α : ℝ → ℝ) : Set ℝ :=
  {x | x ∈ Set.Icc 0 R ∧ x ≤ α x + μ}

/-- Zero is admissible when R and μ are nonnegative and α(0) = 0. -/
theorem zero_mem_envelopeSet
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hμ : 0 ≤ μ) (hα0 : α 0 = 0) :
    0 ∈ envelopeSet R μ α := by
  constructor
  · exact ⟨le_rfl, hR⟩
  · simpa [hα0] using hμ

/-- The bounded envelope set is compact when α is continuous. -/
theorem isCompact_envelopeSet
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hα : Continuous α) :
    IsCompact (envelopeSet R μ α) := by
  have hclosed : IsClosed {x : ℝ | x ≤ α x + μ} := by
    exact isClosed_le continuous_id (hα.add continuous_const)
  have hIcc : IsCompact (Set.Icc (0 : ℝ) R) := isCompact_Icc
  have hsubset :
      envelopeSet R μ α =
        Set.Icc (0 : ℝ) R ∩ {x : ℝ | x ≤ α x + μ} := by
    ext x
    rfl
  rw [hsubset]
  exact hIcc.inter_right hclosed

/-- Compactness and nonemptiness give an attained maximum. -/
theorem exists_max_envelopeSet
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hμ : 0 ≤ μ)
    (hα0 : α 0 = 0) (hα : Continuous α) :
    ∃ κ : ℝ, κ ∈ envelopeSet R μ α ∧
      ∀ x, x ∈ envelopeSet R μ α → x ≤ κ := by
  have hne : (envelopeSet R μ α).Nonempty :=
    ⟨0, zero_mem_envelopeSet R μ α hR hμ hα0⟩
  have hcompact := isCompact_envelopeSet R μ α hR hα
  rcases hcompact.exists_isMaxOn hne
      (continuous_id : Continuous fun x : ℝ => x) with
    ⟨κ, hκ, hmax⟩
  exact ⟨κ, hκ, fun x hx => hmax hx⟩

/-- The selected bounded-envelope value. -/
noncomputable def boundedEnvelope
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hμ : 0 ≤ μ)
    (hα0 : α 0 = 0) (hα : Continuous α) : ℝ :=
  Classical.choose (exists_max_envelopeSet R μ α hR hμ hα0 hα)

/-- The selected envelope value belongs to the defining set. -/
theorem boundedEnvelope_mem
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hμ : 0 ≤ μ)
    (hα0 : α 0 = 0) (hα : Continuous α) :
    boundedEnvelope R μ α hR hμ hα0 hα ∈ envelopeSet R μ α := by
  exact (Classical.choose_spec
    (exists_max_envelopeSet R μ α hR hμ hα0 hα)).1

/-- Every admissible scalar is bounded above by the envelope. -/
theorem le_boundedEnvelope
    (R μ : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hμ : 0 ≤ μ)
    (hα0 : α 0 = 0) (hα : Continuous α)
    {x : ℝ} (hx : x ∈ envelopeSet R μ α) :
    x ≤ boundedEnvelope R μ α hR hμ hα0 hα := by
  exact (Classical.choose_spec
    (exists_max_envelopeSet R μ α hR hμ hα0 hα)).2 x hx

/-- The envelope at zero disturbance is zero under strict internal
dissipation on the bounded interval. -/
theorem boundedEnvelope_zero
    (R : ℝ) (α : ℝ → ℝ)
    (hR : 0 ≤ R) (hα : Continuous α) (hα0 : α 0 = 0)
    (hstrict : ∀ x, 0 < x → x ≤ R → α x < x) :
    boundedEnvelope R 0 α hR le_rfl hα0 hα = 0 := by
  apply le_antisymm
  · have hmem := boundedEnvelope_mem R 0 α hR le_rfl hα0 hα
    rcases hmem with ⟨⟨hlo, hhi⟩, hineq⟩
    by_contra hne
    have hpos : 0 < boundedEnvelope R 0 α hR le_rfl hα0 hα :=
      lt_of_le_of_ne hlo (Ne.symm hne)
    have hlt := hstrict _ hpos hhi
    linarith
  · have hmem := boundedEnvelope_mem R 0 α hR le_rfl hα0 hα
    exact hmem.1.1

end DC03NConv
