namespace MovingSpaceFormal

theorem add_zero_example (n : Nat) : n + 0 = n := by
  rfl

end MovingSpaceFormal


namespace MovingSpaceFormal.CALVerdict

inductive CheckStatus where
  | ok
  | violated
  | indeterminate
  deriving BEq, DecidableEq, Repr

inductive Decision where
  | abstain
  | ghrsReset
  | fail
  | pass
  deriving DecidableEq, Repr

structure Premises where
  scopeId : String
  applicable : Bool
  evidenceComplete : Bool
  resetRequired : Bool
  deriving Repr

def resolve (p : Premises) (checks : List CheckStatus) : Decision :=
  if !p.applicable || !p.evidenceComplete || p.scopeId.isEmpty || checks.isEmpty ||
      checks.contains .indeterminate then
    .abstain
  else if p.resetRequired then
    .ghrsReset
  else if checks.contains .violated then
    .fail
  else
    .pass

theorem empty_check_set_abstains (p : Premises) :
    resolve p [] = .abstain := by
  simp [resolve]

theorem indeterminate_abstains (p : Premises) (checks : List CheckStatus)
    (h : checks.contains .indeterminate = true) :
    resolve p checks = .abstain := by
  simp [resolve, h]

theorem reset_precedes_violation (p : Premises) (checks : List CheckStatus)
    (hApplicable : p.applicable = true)
    (hComplete : p.evidenceComplete = true)
    (hScope : p.scopeId.isEmpty = false)
    (hNonempty : checks.isEmpty = false)
    (hDeterminate : checks.contains .indeterminate = false)
    (hReset : p.resetRequired = true) :
    resolve p checks = .ghrsReset := by
  simp [resolve, hApplicable, hComplete, hScope, hNonempty, hDeterminate, hReset]

theorem violation_precedes_pass (p : Premises) (checks : List CheckStatus)
    (hApplicable : p.applicable = true)
    (hComplete : p.evidenceComplete = true)
    (hScope : p.scopeId.isEmpty = false)
    (hNonempty : checks.isEmpty = false)
    (hDeterminate : checks.contains .indeterminate = false)
    (hNoReset : p.resetRequired = false)
    (hViolated : checks.contains .violated = true) :
    resolve p checks = .fail := by
  simp [resolve, hApplicable, hComplete, hScope, hNonempty, hDeterminate,
    hNoReset, hViolated]

end MovingSpaceFormal.CALVerdict
