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

/--
PASS fixture: the evidence-compatible fibre is a singleton, so its diameter
is zero and the certified upper bound is within tolerance.
-/
def passCertificate : DecisionCertificate Bool where
  diameter := 0
  lower := 0
  upper := 0
  tolerance := 1
  admissible := singletonFibre
  outcomeGap := toyGap
  fibre_nonempty := ⟨true, rfl⟩
  diameter_upper_bound := by
    intro x y hx hy
    subst x
    subst y
    simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n _h
    exact Nat.zero_le n
  lower_le_diameter := Nat.zero_le _
  upper_is_upper_bound := by
    intro x y hx hy
    subst x
    subst y
    simp [toyGap, toyOutcome]
  fail_witness := by
    intro h
    simp at h

/--
FAIL fixture: both states are admissible and their outcomes differ by 3,
which exceeds tolerance 2. The lower witness is constructive.
-/
def failCertificate : DecisionCertificate Bool where
  diameter := 3
  lower := 3
  upper := 3
  tolerance := 2
  admissible := fullFibre
  outcomeGap := toyGap
  fibre_nonempty := ⟨false, trivial⟩
  diameter_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n hbound
    have h := hbound true false trivial trivial
    simpa [toyGap, toyOutcome] using h
  lower_le_diameter := Nat.le_refl _
  upper_is_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  fail_witness := by
    intro _h
    refine ⟨true, false, trivial, trivial, ?_⟩
    simp [toyGap, toyOutcome]

/--
ABSTAIN fixture: the lower bound is at most tolerance, while the valid upper
bound exceeds it. The available certificate cannot settle the decision.
-/
def abstainCertificate : DecisionCertificate Bool where
  diameter := 3
  lower := 1
  upper := 3
  tolerance := 2
  admissible := fullFibre
  outcomeGap := toyGap
  fibre_nonempty := ⟨false, trivial⟩
  diameter_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  diameter_le_of_upper_bound := by
    intro n hbound
    have h := hbound true false trivial trivial
    simpa [toyGap, toyOutcome] using h
  lower_le_diameter := by decide
  upper_is_upper_bound := by
    intro x y _hx _hy
    cases x <;> cases y <;> simp [toyGap, toyOutcome]
  fail_witness := by
    intro h
    simp at h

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

/-- The FAIL fixture exposes its two admissible, separated states. -/
theorem fail_example_witness :
    ∃ x y, failCertificate.admissible x ∧
      failCertificate.admissible y ∧
      failCertificate.tolerance < failCertificate.outcomeGap x y :=
  fail_sound failCertificate fail_example

end MovingSpaceFormal.AG.Examples
