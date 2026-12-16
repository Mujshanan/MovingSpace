import MovingSpaceFormal.AG.Decision

namespace MovingSpaceFormal.AG.Examples

/-- A two-state outcome model used to exercise the abstract AG gate. -/
def toyOutcome : Bool → Nat
  | false => 0
  | true => 3

/-- Absolute difference of the two toy outcomes. -/
def toyGap (x y : Bool) : Nat :=
  if toyOutcome x ≤ toyOutcome y then
    toyOutcome y - toyOutcome x
  else
    toyOutcome x - toyOutcome y

/-- A fibre containing only the state with outcome 3. -/
def singletonFibre (x : Bool) : Prop := x = true

/-- The complete two-state fibre. -/
def fullFibre (_x : Bool) : Prop := True

/-- A physical model whose evidence record selects the singleton fibre. -/
def singletonModel : EvidenceModel Bool Unit where
  physicallyAdmissible := fun _ => True
  evidenceCompatible := fun _ x => singletonFibre x

/-- A physical model whose evidence record admits both states. -/
def fullModel : EvidenceModel Bool Unit where
  physicallyAdmissible := fun _ => True
  evidenceCompatible := fun _ x => fullFibre x

/--
PASS fixture: the evidence-compatible fibre is a singleton, so its diameter
is zero and the certified upper bound is within tolerance.
-/
def passCertificate : DecisionCertificate Bool Unit where
  model := singletonModel
  evidence := ()
  diameter := 0
  lower := 0
  upper := 0
  tolerance := 1
  outcomeGap := toyGap
  fibre_nonempty := ⟨true, ⟨trivial, rfl⟩⟩
  diameter_upper_bound := by
    intro x y hx hy
    have hx' : x = true := hx.2
    have hy' : y = true := hy.2
    subst x
    subst y
    simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n _h
    exact Nat.zero_le n
  lower_witness := by
    refine ⟨true, true, ⟨trivial, rfl⟩, ⟨trivial, rfl⟩, ?_⟩
    simp [toyGap, toyOutcome]
  upper_is_upper_bound := by
    intro x y hx hy
    have hx' : x = true := hx.2
    have hy' : y = true := hy.2
    subst x
    subst y
    simp [toyGap, toyOutcome]

/--
FAIL fixture: both states are admissible and their outcomes differ by 3,
which exceeds tolerance 2. The lower witness belongs to the same evidence
fibre as required by the theorem.
-/
def failCertificate : DecisionCertificate Bool Unit where
  model := fullModel
  evidence := ()
  diameter := 3
  lower := 3
  upper := 3
  tolerance := 2
  outcomeGap := toyGap
  fibre_nonempty := ⟨false, ⟨trivial, trivial⟩⟩
  diameter_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n hbound
    have h := hbound true false ⟨trivial, trivial⟩ ⟨trivial, trivial⟩
    simpa [toyGap, toyOutcome] using h
  lower_witness := by
    refine ⟨true, false, ⟨trivial, trivial⟩, ⟨trivial, trivial⟩, ?_⟩
    simp [toyGap, toyOutcome]
  upper_is_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]

/--
ABSTAIN fixture: the lower bound is at most tolerance, while the valid upper
bound exceeds it. The available certificate cannot settle the decision.
-/
def abstainCertificate : DecisionCertificate Bool Unit where
  model := fullModel
  evidence := ()
  diameter := 3
  lower := 1
  upper := 3
  tolerance := 2
  outcomeGap := toyGap
  fibre_nonempty := ⟨false, ⟨trivial, trivial⟩⟩
  diameter_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n hbound
    have h := hbound true false ⟨trivial, trivial⟩ ⟨trivial, trivial⟩
    simpa [toyGap, toyOutcome] using h
  lower_witness := by
    refine ⟨true, false, ⟨trivial, trivial⟩, ⟨trivial, trivial⟩, ?_⟩
    simp [toyGap, toyOutcome]
  upper_is_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]

/-- The singleton fixture produces PASS. -/
theorem pass_example :
    classify passCertificate = Verdict.pass := by
  rfl

/-- The two-state fixture produces FAIL. -/
theorem fail_example :
    classify failCertificate = Verdict.fail := by
  rfl

/-- The interval fixture produces ABSTAIN. -/
theorem abstain_example :
    classify abstainCertificate = Verdict.abstain := by
  rfl

/-- The FAIL fixture exposes two states in the same evidence fibre. -/
theorem fail_example_witness :
    ∃ x y, evidenceFibre failCertificate.model failCertificate.evidence x ∧
      evidenceFibre failCertificate.model failCertificate.evidence y ∧
      failCertificate.tolerance < failCertificate.outcomeGap x y :=
  fail_sound failCertificate fail_example

end MovingSpaceFormal.AG.Examples
