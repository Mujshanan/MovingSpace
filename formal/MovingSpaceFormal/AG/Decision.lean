namespace MovingSpaceFormal.AG

/-- The three-valued decision returned by the AG gate. -/
inductive Verdict where
  | pass
  | fail
  | abstain
  deriving DecidableEq, Repr

/--
A bounded, natural-number model of an AG decision certificate.

The field `diameter` is characterized as the least natural-number upper
bound of all outcome gaps on the admissible fibre. This makes the connection
between the declared fibre and its diameter explicit, rather than treating
the diameter as an unconstrained input.

This is a first Lean-core model. The general real-valued and potentially
unbounded engineering case remains a later extension.
-/
structure DecisionCertificate (State : Type) where
  diameter : Nat
  lower : Nat
  upper : Nat
  tolerance : Nat
  admissible : State → Prop
  outcomeGap : State → State → Nat
  fibre_nonempty : ∃ x, admissible x
  /-- Every admissible outcome gap is bounded by the declared diameter. -/
  diameter_upper_bound :
    ∀ x y, admissible x → admissible y → outcomeGap x y ≤ diameter
  /-- The declared diameter is the least natural-number upper bound. -/
  diameter_le_of_upper_bound :
    ∀ n, (∀ x y, admissible x → admissible y → outcomeGap x y ≤ n) →
      diameter ≤ n
  lower_le_diameter : lower ≤ diameter
  /-- The certificate's proposed upper bound covers every admissible pair. -/
  upper_is_upper_bound :
    ∀ x y, admissible x → admissible y → outcomeGap x y ≤ upper
  /--
  Constructive FAIL obligation: whenever the certified lower bound exceeds
  tolerance, provide two admissible states whose outcome gap exceeds it.
  -/
  fail_witness :
    tolerance < lower →
      ∃ x y, admissible x ∧ admissible y ∧ tolerance < outcomeGap x y

/-- The AG decision rule, with PASS taking precedence over FAIL. -/
def classify {State : Type} (c : DecisionCertificate State) : Verdict :=
  if c.upper ≤ c.tolerance then
    Verdict.pass
  else if c.tolerance < c.lower then
    Verdict.fail
  else
    Verdict.abstain

/--
PASS soundness: a certified upper enclosure of all admissible outcome gaps
below tolerance implies that the true fibre diameter is below tolerance.
-/
theorem pass_sound {State : Type} (c : DecisionCertificate State)
    (h : classify c = Verdict.pass) :
    c.diameter ≤ c.tolerance := by
  by_cases hu : c.upper ≤ c.tolerance
  · rw [classify, if_pos hu] at h
    exact Nat.le_trans
      (c.diameter_le_of_upper_bound c.upper c.upper_is_upper_bound) hu
  · by_cases hl : c.tolerance < c.lower
    · rw [classify, if_neg hu, if_pos hl] at h
      cases h
    · rw [classify, if_neg hu, if_neg hl] at h
      cases h

/--
FAIL soundness: a certified lower bound above tolerance yields two admissible
states whose outcome gap exceeds tolerance.
-/
theorem fail_sound {State : Type} (c : DecisionCertificate State)
    (h : classify c = Verdict.fail) :
    ∃ x y, c.admissible x ∧ c.admissible y ∧
      c.tolerance < c.outcomeGap x y := by
  by_cases hu : c.upper ≤ c.tolerance
  · rw [classify, if_pos hu] at h
    cases h
  · by_cases hl : c.tolerance < c.lower
    · rw [classify, if_neg hu, if_pos hl] at h
      exact c.fail_witness hl
    · rw [classify, if_neg hu, if_neg hl] at h
      cases h

/--
ABSTAIN semantics: the available certificate establishes neither the PASS
upper-bound inequality nor the FAIL lower-bound inequality. This does not
assert that the underlying mathematical proposition is undecidable.
-/
theorem abstain_not_certified {State : Type}
    (c : DecisionCertificate State)
    (h : classify c = Verdict.abstain) :
    ¬ c.upper ≤ c.tolerance ∧ ¬ c.tolerance < c.lower := by
  by_cases hu : c.upper ≤ c.tolerance
  · rw [classify, if_pos hu] at h
    cases h
  · by_cases hl : c.tolerance < c.lower
    · rw [classify, if_neg hu, if_pos hl] at h
      cases h
    · exact ⟨hu, hl⟩

/-- The decision rule always returns exactly one of the three verdicts. -/
theorem classify_complete {State : Type}
    (c : DecisionCertificate State) :
    classify c = Verdict.pass ∨
    classify c = Verdict.fail ∨
    classify c = Verdict.abstain := by
  by_cases hu : c.upper ≤ c.tolerance
  · rw [classify, if_pos hu]
    exact Or.inl rfl
  · by_cases hl : c.tolerance < c.lower
    · rw [classify, if_neg hu, if_pos hl]
      exact Or.inr (Or.inl rfl)
    · rw [classify, if_neg hu, if_neg hl]
      exact Or.inr (Or.inr rfl)

end MovingSpaceFormal.AG
