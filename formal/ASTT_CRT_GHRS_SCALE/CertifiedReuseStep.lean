import Mathlib.Data.Real.Basic

namespace ASTT_CRT_GHRS_SCALE.CertifiedReuseStep

/-- Scalar form of the certified Neumann/residual envelope.
    The operator-level inverse estimate is an explicit certificate input;
    this structure does not silently assume that a contraction bound has
    been proved from an arbitrary matrix. -/
structure NeumannResidualCertificate where
  alpha : ℝ
  rhoUpper : ℝ
  residualUpper : ℝ
  inverseNormUpper : ℝ
  solveDefectUpper : ℝ
  hAlphaNonneg : 0 ≤ alpha
  hRhoNonneg : 0 ≤ rhoUpper
  hRhoContractive : rhoUpper < 1
  hResidualNonneg : 0 ≤ residualUpper
  hInverseNonneg : 0 ≤ inverseNormUpper
  hNeumannInverseBound :
    inverseNormUpper ≤ alpha / (1 - rhoUpper)
  hResidualDefectBound :
    solveDefectUpper ≤ inverseNormUpper * residualUpper

/-- The solve defect is bounded by the independently supplied Neumann
    inverse envelope times the residual enclosure. -/
theorem neumann_residual_defect_bound
    (c : NeumannResidualCertificate) :
    c.solveDefectUpper ≤
      (c.alpha / (1 - c.rhoUpper)) * c.residualUpper := by
  have hden : 0 ≤ c.alpha / (1 - c.rhoUpper) :=
    div_nonneg c.hAlphaNonneg (by linarith)
  calc
    c.solveDefectUpper ≤ c.inverseNormUpper * c.residualUpper :=
      c.hResidualDefectBound
    _ ≤ (c.alpha / (1 - c.rhoUpper)) * c.residualUpper :=
      mul_le_mul_of_nonneg_right c.hNeumannInverseBound c.hResidualNonneg

/-- The gate is a conjunction of admissibility, evidence, history transport,
    conclusive regime information, absence of prohibited events, the
    method-specific contraction check, and governance budgets. -/
structure AcceptedReuseGate where
  stateAdmissible : Prop
  evidenceValid : Prop
  historyTransportValid : Prop
  regimeConclusive : Prop
  noProhibitedEvent : Prop
  contractionCertified : Prop
  slackNonnegative : Prop
  resourceWithinBudget : Prop
  accepted :
    stateAdmissible ∧ evidenceValid ∧ historyTransportValid ∧
      regimeConclusive ∧ noProhibitedEvent ∧ contractionCertified ∧
      slackNonnegative ∧ resourceWithinBudget

/-- A one-step reuse certificate. The exact transition may have a bounded
    inconsistency tau with the previous exact state. The computed transition
    has a certified defect, here supplied by a Neumann/residual certificate. -/
structure ReuseStepCertificate where
  transfer : ℝ → ℝ
  exactTransition : ℝ → ℝ
  computedTransition : ℝ → ℝ
  previousExact : ℝ
  previousApprox : ℝ
  currentExact : ℝ
  transferBound : ℝ
  transitionLipschitz : ℝ
  transitionInconsistency : ℝ
  hTransferNonneg : 0 ≤ transferBound
  hLipschitzNonneg : 0 ≤ transitionLipschitz
  hTransfer :
    |transfer previousExact - transfer previousApprox| ≤
      transferBound * |previousExact - previousApprox|
  hLipschitz :
    |exactTransition (transfer previousExact) -
      exactTransition (transfer previousApprox)| ≤
      transitionLipschitz *
        |transfer previousExact - transfer previousApprox|
  hInconsistency :
    |currentExact - exactTransition (transfer previousExact)| ≤
      transitionInconsistency
  neumann : NeumannResidualCertificate
  hComputedDefect :
    |exactTransition (transfer previousApprox) -
      computedTransition (transfer previousApprox)| ≤
      neumann.solveDefectUpper
  gate : AcceptedReuseGate
  hGateAccepted : gate.accepted

/-- The local recurrence is derived from the accepted step certificates;
    it is not a field supplied by the caller. -/
theorem certified_reuse_step_error
    (c : ReuseStepCertificate) :
    |c.currentExact -
      c.computedTransition (c.transfer c.previousApprox)| ≤
      c.transitionLipschitz * c.transferBound *
        |c.previousExact - c.previousApprox| +
      c.neumann.solveDefectUpper + c.transitionInconsistency := by
  have hTransferScaled :
      c.transitionLipschitz *
        |c.transfer c.previousExact - c.transfer c.previousApprox| ≤
      c.transitionLipschitz * c.transferBound *
        |c.previousExact - c.previousApprox| :=
    mul_le_mul_of_nonneg_left c.hTransfer c.hLipschitzNonneg
  have hFirst :
      |c.currentExact -
        c.exactTransition (c.transfer c.previousApprox)| ≤
      c.transitionInconsistency +
        c.transitionLipschitz * c.transferBound *
          |c.previousExact - c.previousApprox| := by
    calc
      |c.currentExact -
          c.exactTransition (c.transfer c.previousApprox)| ≤
        |c.currentExact -
            c.exactTransition (c.transfer c.previousExact)| +
          |c.exactTransition (c.transfer c.previousExact) -
            c.exactTransition (c.transfer c.previousApprox)| :=
        abs_sub_le _ _ _
      _ ≤ c.transitionInconsistency +
          c.transitionLipschitz *
            |c.transfer c.previousExact - c.transfer c.previousApprox| :=
        add_le_add c.hInconsistency c.hLipschitz
      _ ≤ c.transitionInconsistency +
          c.transitionLipschitz * c.transferBound *
            |c.previousExact - c.previousApprox| :=
        add_le_add_left hTransferScaled _
  calc
    |c.currentExact -
        c.computedTransition (c.transfer c.previousApprox)| ≤
      |c.currentExact -
          c.exactTransition (c.transfer c.previousApprox)| +
        |c.exactTransition (c.transfer c.previousApprox) -
          c.computedTransition (c.transfer c.previousApprox)| :=
      abs_sub_le _ _ _
    _ ≤ (c.transitionInconsistency +
          c.transitionLipschitz * c.transferBound *
            |c.previousExact - c.previousApprox|) +
        c.neumann.solveDefectUpper :=
      add_le_add hFirst c.hComputedDefect
    _ = c.transitionLipschitz * c.transferBound *
          |c.previousExact - c.previousApprox| +
        c.neumann.solveDefectUpper + c.transitionInconsistency := by
      ring

end ASTT_CRT_GHRS_SCALE.CertifiedReuseStep
