import Mathlib

namespace MovingSpaceFormal
namespace GHRS

/--
The formal core uses Nat resource quantities. This is a discrete
resource instance of GHRS; it does not claim to formalize arbitrary
real-valued resource models.
-/
inductive State (P : Type u) where
  | live : P → Nat → Nat → State P
  | abstain : State P
  deriving DecidableEq

structure Config (P : Type u) where
  progress : P → P → Prop
  compatible : P → P → Prop
  verified : P → P → Prop
  horizon : Nat
  driftBudget : Nat
  margin : P → Nat
  horizonCost : P → Nat
  driftCost : P → Nat

def nextSlack (C : Config P) (u : P) (s : Nat) : Nat :=
  min (s - C.margin u) (C.horizon - C.horizonCost u)

def nextDrift (C : Config P) (u : P) (w : Nat) : Nat :=
  w + C.driftCost u

def Checks (C : Config P) (r : P → P) (u : P)
    (s w : Nat) : Prop :=
  C.progress u (r u) ∧
  C.compatible u (r u) ∧
  C.verified u (r u) ∧
  s ≤ C.horizon ∧
  w ≤ C.driftBudget ∧
  C.margin u ≤ s ∧
  C.horizonCost u ≤ C.horizon ∧
  nextDrift C u w ≤ C.driftBudget

/-- One GHRS revision. Bottom is absorbing. -/
def step (C : Config P) (r : P → P) : State P → State P
  | .abstain => .abstain
  | .live u s w =>
      if Checks C r u s w then
        .live (r u) (nextSlack C u s) (nextDrift C u w)
      else
        .abstain

@[simp] theorem step_abstain (C : Config P) (r : P → P) :
    step C r .abstain = .abstain := rfl

/-- Exact one-step characterization of a surviving revision. -/
theorem step_live_iff (C : Config P) (r : P → P)
    (u : P) (s w : Nat) :
    step C r (.live u s w) =
      .live (r u) (nextSlack C u s) (nextDrift C u w)
      ↔ Checks C r u s w := by
  simp [step]

/-- A failed gate, verification, slack, horizon, or drift check abstains. -/
theorem step_failed (C : Config P) (r : P → P)
    (u : P) (s w : Nat) (h : ¬ Checks C r u s w) :
    step C r (.live u s w) = .abstain := by
  simp [step, h]

/-- Executing any finite revision list from bottom remains at bottom. -/
def run (C : Config P) : List (P → P) → State P → State P
  | [], st => st
  | r :: rs, st => run C rs (step C r st)

theorem run_abstain_absorbing (C : Config P)
    (rs : List (P → P)) :
    run C rs .abstain = .abstain := by
  induction rs with
  | nil => rfl
  | cons r rs ih => simp [run, step, ih]

/--
Conservative reserve comparison. The encoded reserve is no larger
than the concrete reserve when encoded costs are upper bounds and
encoded initial reserve/horizon are lower bounds.
-/
theorem encoded_reserve_le_concrete
    (s q H HW delta margin gamma horizonCost : Nat)
    (hs : s ≤ q)
    (hH : H ≤ HW)
    (hdelta : margin ≤ delta)
    (hgamma : horizonCost ≤ gamma) :
    min (s - delta) (H - gamma) ≤
      min (q - margin) (HW - horizonCost) := by
  exact min_le_min (by omega) (by omega)

/-- Encoded cumulative drift is an upper bound on concrete drift. -/
theorem encoded_drift_ge_concrete
    (w d kappa drift : Nat)
    (hw : d ≤ w)
    (hcost : drift ≤ kappa) :
    d + drift ≤ w + kappa := by
  omega

/-- An encoded budget pass implies the concrete budget pass. -/
theorem concrete_drift_budget
    (d w B BW : Nat)
    (hdw : d ≤ w)
    (hpass : w ≤ B)
    (hbudget : B ≤ BW) :
    d ≤ BW := by
  exact le_trans hdw (le_trans hpass hbudget)

/--
A workflow contract contains both directions needed for a genuine
instantiation: valid concrete steps are encoded, and every accepted
encoded gate/verification pair has a concrete workflow realization.
The realization field is an application-specific obligation, not a
consequence of the abstract GHRS transition theorem.
-/
structure WorkflowContract (X R P E : Type) (C : Config P) where
  alpha : X → P
  lift : R → P → P
  stepW : X → R → X → Prop
  admissible : X → R → X → Prop
  evidence : X → R → X → E → Prop
  claimsSound : X → R → X → E → Prop
  marginW : X → R → X → Nat
  horizonCostW : X → R → X → Nat
  driftW : X → R → X → Nat
  gate_sound : ∀ x r x' ε,
    admissible x r x' →
    evidence x r x' ε →
    C.progress (alpha x) (alpha x') ∧
      C.compatible (alpha x) (alpha x')
  verifier_sound : ∀ x r x' ε,
    evidence x r x' ε →
    C.verified (alpha x) (alpha x')
  evidence_sound : ∀ x r x' ε,
    evidence x r x' ε →
    admissible x r x' ∧ claimsSound x r x' ε
  transition_preserved : ∀ x r x',
    stepW x r x' →
    lift r (alpha x) = alpha x'
  margin_bound : ∀ x r x' ε,
    stepW x r x' →
    admissible x r x' →
    evidence x r x' ε →
    marginW x r x' ≤ C.margin (alpha x)
  horizon_bound : ∀ x r x' ε,
    stepW x r x' →
    admissible x r x' →
    evidence x r x' ε →
    horizonCostW x r x' ≤ C.horizonCost (alpha x)
  drift_bound : ∀ x r x' ε,
    stepW x r x' →
    admissible x r x' →
    evidence x r x' ε →
    driftW x r x' ≤ C.driftCost (alpha x)
  realization : ∀ x r,
    C.progress (alpha x) (lift r (alpha x)) →
    C.compatible (alpha x) (lift r (alpha x)) →
    C.verified (alpha x) (lift r (alpha x)) →
    ∃ x' ε,
      stepW x r x' ∧ admissible x r x' ∧ evidence x r x' ε

/-- A valid concrete transition supplies all three encoded gate checks. -/
theorem concrete_step_checks
    {X R P E : Type} {C : Config P}
    (W : WorkflowContract X R P E C)
    (x : X) (r : R) (x' : X) (ε : E)
    (hstep : W.stepW x r x')
    (hadm : W.admissible x r x')
    (hevid : W.evidence x r x' ε) :
    C.progress (W.alpha x) (W.lift r (W.alpha x)) ∧
    C.compatible (W.alpha x) (W.lift r (W.alpha x)) ∧
    C.verified (W.alpha x) (W.lift r (W.alpha x)) := by
  have htarget := W.transition_preserved x r x' hstep
  obtain ⟨hp, hc⟩ := W.gate_sound x r x' ε hadm hevid
  have hv := W.verifier_sound x r x' ε hevid
  exact ⟨by simpa [htarget] using hp,
    by simpa [htarget] using hc,
    by simpa [htarget] using hv⟩

/-- The contract's three resource inequalities are conservative. -/
theorem concrete_costs_bounded
    {X R P E : Type} {C : Config P}
    (W : WorkflowContract X R P E C)
    (x : X) (r : R) (x' : X) (ε : E)
    (hstep : W.stepW x r x')
    (hadm : W.admissible x r x')
    (hevid : W.evidence x r x' ε) :
    W.marginW x r x' ≤ C.margin (W.alpha x) ∧
    W.horizonCostW x r x' ≤ C.horizonCost (W.alpha x) ∧
    W.driftW x r x' ≤ C.driftCost (W.alpha x) := by
  exact ⟨W.margin_bound x r x' ε hstep hadm hevid,
    W.horizon_bound x r x' ε hstep hadm hevid,
    W.drift_bound x r x' ε hstep hadm hevid⟩

/--
Every encoded transition whose structural and independent-verification
checks pass has a real workflow witness, provided the instantiation's
explicit realization/reflection obligation holds.
-/
theorem accepted_encoded_step_has_workflow_witness
    {X R P E : Type} {C : Config P}
    (W : WorkflowContract X R P E C)
    (x : X) (r : R) (s w : Nat)
    (hchecks : Checks C (W.lift r) (W.alpha x) s w) :
    ∃ x' ε,
      W.stepW x r x' ∧
      W.alpha x' = W.lift r (W.alpha x) ∧
      W.admissible x r x' ∧
      W.evidence x r x' ε ∧
      W.claimsSound x r x' ε := by
  obtain ⟨x', ε, hstep, hadm, hevid⟩ :=
    W.realization x r hchecks.1 hchecks.2.1 hchecks.2.2.1
  have htarget := W.transition_preserved x r x' hstep
  have hclaims := (W.evidence_sound x r x' ε hevid).2
  exact ⟨x', ε, hstep, htarget.symm, hadm, hevid, hclaims⟩

end GHRS
end MovingSpaceFormal
