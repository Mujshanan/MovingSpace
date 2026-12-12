import Mathlib.Analysis.Calculus.Deriv.Mul

/-!
# Analytic product rules for moving projections

These wrappers expose Mathlib's strict-derivative rules for composition and
application of continuous linear maps. Strict differentiability is stronger
than ordinary differentiability; the resulting derivatives therefore also
give ordinary HasDerivAt results via the strict-derivative conversion.

The pointwise identities P(t) ∘ P(t) = P(t) and u(t) = P(t)(u(t))
must still be differentiated by a subsequent uniqueness-of-derivative step.
-/

namespace MovingSpaceFormal

variable {E F G H : Type*}
  [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]
  [NormedAddCommGroup G] [NormedSpace ℝ G]
  [NormedAddCommGroup H] [NormedSpace ℝ H]

/-- Product rule for a differentiable composition of continuous linear maps. -/
theorem strict_deriv_clm_comp
    (P : ℝ → G →L[ℝ] H) (Q : ℝ → E →L[ℝ] G)
    (P' : G →L[ℝ] H) (Q' : E →L[ℝ] G) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hQ : HasStrictDerivAt Q Q' t) :
    HasStrictDerivAt
      (fun s => P s ∘L Q s)
      (P' ∘L Q t + P t ∘L Q') t := by
  simpa using hP.clm_comp hQ

/-- Product rule for applying a differentiable operator path to a vector path. -/
theorem strict_deriv_clm_apply
    (P : ℝ → E →L[ℝ] F) (u : ℝ → E)
    (P' : E →L[ℝ] F) (u' : E) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hu : HasStrictDerivAt u u' t) :
    HasStrictDerivAt
      (fun s => P s (u s))
      (P' (u t) + P t u') t := by
  exact hP.clm_apply hu

/-- The composition rule also supplies the ordinary derivative statement. -/
theorem deriv_clm_comp
    (P : ℝ → G →L[ℝ] H) (Q : ℝ → E →L[ℝ] G)
    (P' : G →L[ℝ] H) (Q' : E →L[ℝ] G) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hQ : HasStrictDerivAt Q Q' t) :
    HasDerivAt
      (fun s => P s ∘L Q s)
      (P' ∘L Q t + P t ∘L Q') t :=
  (strict_deriv_clm_comp P Q P' Q' t hP hQ).hasDerivAt

/-- The application rule also supplies the ordinary derivative statement. -/
theorem deriv_clm_apply
    (P : ℝ → E →L[ℝ] F) (u : ℝ → E)
    (P' : E →L[ℝ] F) (u' : E) (t : ℝ)
    (hP : HasStrictDerivAt P P' t)
    (hu : HasStrictDerivAt u u' t) :
    HasDerivAt
      (fun s => P s (u s))
      (P' (u t) + P t u') t :=
  (strict_deriv_clm_apply P u P' u' t hP hu).hasDerivAt

end MovingSpaceFormal
