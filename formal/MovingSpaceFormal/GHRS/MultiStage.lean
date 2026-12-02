import Mathlib

/-!
# GHRS multi-stage governance kernel

The state records representation and formulation identity separately from
physical/configuration coordinates. Only the declared stage index is used by
the progression relation; physical loads and design parameters may vary in
any direction. Candidate rejection is distinct from mandatory abstention.
-/

namespace MovingSpaceFormal.GHRS.MultiStage

structure WorkflowState (Rep Form Load Param : Type) where
  representation : Rep
  formulation : Form
  stage : Nat
  load : Load
  parameters : Param

/-- Declared stage progression; no monotonicity is imposed on load or parameters. -/
def StageProgress {R F L P : Type}
    (u v : WorkflowState R F L P) : Prop := u.stage ≤ v.stage

structure GateReport where
  admissibility : Bool
  progression : Bool
  compatibility : Bool
  evidence : Bool
  reserveSlack : Bool
  horizonCap : Bool
  driftBudget : Bool
  deriving DecidableEq, Repr

def GateReport.passed (g : GateReport) : Bool :=
  g.admissibility && g.progression && g.compatibility && g.evidence &&
    g.reserveSlack && g.horizonCap && g.driftBudget

inductive KernelState (S : Type) where
  | live : S → KernelState S
  | abstained : Nat → KernelState S
  deriving Repr

inductive Disposition where
  | accepted
  | rejected
  | abstained
  deriving DecidableEq, Repr

structure TransitionResult (S : Type) where
  state : KernelState S
  disposition : Disposition
  deriving Repr

/-- A failed proposal can be rejected recoverably or trigger mandatory abstention. -/
def evaluate {S : Type} (state : KernelState S) (proposed : S)
    (gates : GateReport) (mandatoryFailure : Bool) (stepIndex : Nat) :
    TransitionResult S :=
  match state with
  | .abstained k => ⟨.abstained k, .abstained⟩
  | .live current =>
      if gates.passed then ⟨.live proposed, .accepted⟩
      else if mandatoryFailure then ⟨.abstained stepIndex, .abstained⟩
      else ⟨.live current, .rejected⟩

@[simp] theorem evaluate_abstained {S : Type} (k : Nat) (proposed : S)
    (gates : GateReport) (mandatoryFailure : Bool) (stepIndex : Nat) :
    evaluate (.abstained k) proposed gates mandatoryFailure stepIndex =
      ⟨.abstained k, .abstained⟩ := by
  rfl

theorem evaluate_rejection_preserves_state {S : Type} (current proposed : S)
    (gates : GateReport) (mandatoryFailure : Bool) (stepIndex : Nat)
    (hfail : gates.passed = false)
    (hnonfatal : mandatoryFailure = false) :
    evaluate (.live current) proposed gates mandatoryFailure stepIndex =
      ⟨.live current, .rejected⟩ := by
  simp [evaluate, hfail, hnonfatal]

theorem evaluate_mandatory_failure_abstains {S : Type}
    (current proposed : S) (gates : GateReport)
    (mandatoryFailure : Bool) (stepIndex : Nat)
    (hfail : gates.passed = false) (hfatal : mandatoryFailure = true) :
    evaluate (.live current) proposed gates mandatoryFailure stepIndex =
      ⟨.abstained stepIndex, .abstained⟩ := by
  simp [evaluate, hfail, hfatal]

theorem evaluate_accepts_when_all_gates_pass {S : Type}
    (current proposed : S) (gates : GateReport)
    (hpass : gates.passed = true) (mandatoryFailure : Bool)
    (stepIndex : Nat) :
    evaluate (.live current) proposed gates mandatoryFailure stepIndex =
      ⟨.live proposed, .accepted⟩ := by
  simp [evaluate, hpass]

end MovingSpaceFormal.GHRS.MultiStage
