import GacfDc.LocalOpt
import GacfDc.TwoNodeSpectralRadius
import GacfDc.CSSG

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

/-- For either Gate label, both sound and unsound candidate/error-bound
instances exist. Thus the Gate label alone carries neither a soundness proof
nor a proof that the candidate is unsound. This is a logical non-implication
result, not a claim about any particular Gate classifier's statistical
performance. -/
theorem gate_decision_does_not_determine_error_bound
    (_gate : GateDecision) :
    (∃ uStar uHat radius : ℝ,
      0 ≤ radius ∧ |uStar - uHat| ≤ radius) ∧
    (∃ uStar uHat radius : ℝ,
      0 ≤ radius ∧ ¬ (|uStar - uHat| ≤ radius)) := by
  constructor
  · exact ⟨0, 0, 0, le_rfl, by norm_num⟩
  · exact ⟨0, 10, 1, by norm_num, by norm_num⟩

/-- The routing layer sends every non-certified status to the Fallback.
This proves routing, not successful termination or correctness of the
fallback solver; those require separate solver assumptions. -/
inductive PipelineRoute
  | returnCertificate
  | invokeFallback
  deriving DecidableEq, Repr

def routePipeline (status : PipelineStatus) : PipelineRoute :=
  match status with
  | .certified => .returnCertificate
  | .filtered => .invokeFallback
  | .notCertified => .invokeFallback

theorem nonCertified_routes_to_fallback
    (status : PipelineStatus) (hStatus : status ≠ .certified) :
    routePipeline status = .invokeFallback := by
  cases status with
  | filtered => rfl
  | notCertified => rfl
  | certified => exact (hStatus rfl).elim

end GacfDc.CertificationBoundary
