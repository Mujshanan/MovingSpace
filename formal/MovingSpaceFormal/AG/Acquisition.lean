import MovingSpaceFormal.AG.Enclosure

namespace MovingSpaceFormal.AG

/--
A proposed evidence-acquisition action carries a post-action certificate for
each possible observation. The contract explicitly quantifies over every
possible observation, so closure is robust rather than merely expected.
-/
structure EvidenceActionContract
    (State Evidence Observation : Type) where
  cost : Nat
  nextCertificate : Evidence → Observation →
    DecisionCertificate State Evidence
  possibleObservation : Evidence → Observation → Prop
  outcome : State → Nat
  gap_matches_outcome :
    ∀ e o x y,
      (nextCertificate e o).outcomeGap x y =
        natOutcomeGap (outcome x) (outcome y)
  intervalLower : Evidence → Observation → Nat
  intervalUpper : Evidence → Observation → Nat
  interval_ordered :
    ∀ e o, possibleObservation e o →
      intervalLower e o ≤ intervalUpper e o
  outcome_enclosed :
    ∀ e o, possibleObservation e o →
      ∀ x,
        evidenceFibre (nextCertificate e o).model
          (nextCertificate e o).evidence x →
        intervalLower e o ≤ outcome x ∧
          outcome x ≤ intervalUpper e o

/--
Robust closure theorem: if every possible observation produced by an action
has a certified outcome interval no wider than tolerance, then every
post-action evidence fibre has diameter within tolerance.

This is the formal AG interface for an ABSTAIN closure action. It does not
claim that the interval estimator is valid; that is an upstream proof
obligation of the numerical, ROM, measurement or solver engine.
-/
theorem action_guarantees_robust_closure
    {State Evidence Observation : Type}
    (action : EvidenceActionContract State Evidence Observation)
    (evidence : Evidence)
    (tolerance : Nat)
    (all_possible_outcomes_close :
      ∀ observation,
        action.possibleObservation evidence observation →
        action.intervalUpper evidence observation -
          action.intervalLower evidence observation ≤ tolerance) :
    ∀ observation,
      action.possibleObservation evidence observation →
      (action.nextCertificate evidence observation).diameter ≤ tolerance := by
  intro observation hpossible
  apply Nat.le_trans
    (diameter_le_of_uniform_outcome_interval
      (action.nextCertificate evidence observation)
      action.outcome
      (action.gap_matches_outcome evidence observation)
      (action.intervalLower evidence observation)
      (action.intervalUpper evidence observation)
      (action.interval_ordered evidence observation hpossible)
      (action.outcome_enclosed evidence observation hpossible))
    (all_possible_outcomes_close observation hpossible)

/--
The robust closure guarantee is independent of the action's price. Cost
optimization may therefore be performed over actions satisfying this
predicate without changing the soundness theorem.
-/
def RobustlyCloses
    {State Evidence Observation : Type}
    (action : EvidenceActionContract State Evidence Observation)
    (evidence : Evidence) (tolerance : Nat) : Prop :=
  ∀ observation,
    action.possibleObservation evidence observation →
    (action.nextCertificate evidence observation).diameter ≤ tolerance

/-- The closure theorem establishes the advertised robust-closure predicate. -/
theorem action_closes_robustly
    {State Evidence Observation : Type}
    (action : EvidenceActionContract State Evidence Observation)
    (evidence : Evidence)
    (tolerance : Nat)
    (hclose :
      ∀ observation,
        action.possibleObservation evidence observation →
        action.intervalUpper evidence observation -
          action.intervalLower evidence observation ≤ tolerance) :
    RobustlyCloses action evidence tolerance :=
  action_guarantees_robust_closure action evidence tolerance hclose

end MovingSpaceFormal.AG
