import GacfDc.LocalOpt
import GacfDc.TwoNodeSpectralRadius

/-!
# GACF-DC: Heuristic–Certification Separation

The Gate controls whether a proposal is tested. The Verifier alone supplies
the theorem-backed evidence required for CERTIFIED. Heuristic scores are
intentionally absent from the verifier's evidence type.
-/

namespace GacfDc.CertificationBoundary

open GacfDc.LocalOpt

/-- The Gate's decision is operational, not a mathematical predicate. -/
inductive GateDecision
  | reject
  | admit
  deriving DecidableEq, Repr

/-- Observable pipeline outcomes. FILTERED is not a claim of inadmissibility. -/
inductive PipelineStatus
  | filtered
  | notCertified
  | certified
  deriving DecidableEq, Repr

/--
The complete formal obligations for a candidate.

Enclosure and Contraction are explicit theorem-specific propositions.
They are abstract here: this module does not claim to prove Theorem 4.6.
The small-gain field is connected directly to the already formalized
two-node predicate.
-/
structure FormalObligations
    (cfg : TwoNodeLoop) (Enclosure Contraction : Prop) : Prop where
  smallGain : SmallGain2Node cfg
  enclosure : Enclosure
  contraction : Contraction

/-- A Verifier result can exist only with proofs of every formal obligation. -/
abbrev VerifierResult
    (cfg : TwoNodeLoop) (Enclosure Contraction : Prop) :=
  Option (FormalObligations cfg Enclosure Contraction)

/--
Pipeline semantics. A rejected proposal is filtered without a mathematical
verdict. An admitted proposal is certified exactly when the Verifier returns
a complete proof-bearing result. The heuristic score is recorded as an input
to the orchestration layer but is not inspected here.
-/
def runPipeline
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (gate : GateDecision) (_heuristicScore : ℝ)
    (verified : VerifierResult cfg Enclosure Contraction) :
    PipelineStatus :=
  match gate with
  | .reject => .filtered
  | .admit =>
      match verified with
      | .none => .notCertified
      | .some _ => .certified

/-- CERTIFIED can be emitted only after Gate admission and Verifier success. -/
theorem certified_iff_gate_admitted_and_verifier_passed
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (gate : GateDecision) (score : ℝ)
    (verified : VerifierResult cfg Enclosure Contraction) :
    runPipeline gate score verified = .certified
      ↔ gate = .admit ∧ verified.isSome := by
  cases gate <;> cases verified <;> simp [runPipeline]

/-- A rejected candidate is FILTERED regardless of the Verifier result. -/
theorem gate_rejection_is_only_filtering
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (score : ℝ) (verified : VerifierResult cfg Enclosure Contraction) :
    runPipeline .reject score verified = .filtered := by
  rfl

/-- Heuristic scores cannot change the result once Gate and Verifier outputs
are fixed. This captures the absence of a heuristic-to-certificate path. -/
theorem heuristic_score_irrelevant
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (gate : GateDecision) (score₁ score₂ : ℝ)
    (verified : VerifierResult cfg Enclosure Contraction) :
    runPipeline gate score₁ verified = runPipeline gate score₂ verified := by
  rfl

/-- Favorable heuristic information alone cannot produce CERTIFIED:
without Verifier evidence, an admitted proposal is NOT_CERTIFIED. -/
theorem heuristic_alone_never_certifies
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (score : ℝ) :
    runPipeline .admit score
      (none : VerifierResult cfg Enclosure Contraction) = .notCertified := by
  rfl

/-- The formal verifier's small-gain obligation is precisely the existing
two-node small-gain predicate; it is not replaced by a learned score. -/
theorem verifier_evidence_implies_two_node_small_gain
    {cfg : TwoNodeLoop} {Enclosure Contraction : Prop}
    (evidence : FormalObligations cfg Enclosure Contraction) :
    SmallGain2Node cfg :=
  evidence.smallGain

/-- A Gate rejection does not imply failure of the small-gain predicate.
For any mathematically small-gain-admissible configuration, the Gate may
still decline to allocate testing resources. -/
theorem gate_rejection_does_not_imply_small_gain_failure
    {cfg : TwoNodeLoop} (hSmall : SmallGain2Node cfg) :
    runPipeline .reject 0
      (none : VerifierResult cfg True True) = .filtered
      ∧ SmallGain2Node cfg := by
  exact ⟨rfl, hSmall⟩

end GacfDc.CertificationBoundary
