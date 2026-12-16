import MovingSpaceFormal.AG.Decision

namespace MovingSpaceFormal.AG

/--
If the new evidence fibre is contained in the old fibre and the decision
outcome-gap function is unchanged, the old certified upper bound remains
valid for the new fibre.
-/
theorem inherited_upper_bound {State EvidenceOld EvidenceNew : Type}
    (oldCert : DecisionCertificate State EvidenceOld)
    (newCert : DecisionCertificate State EvidenceNew)
    (new_fibre_subset_old :
      ∀ x, evidenceFibre newCert.model newCert.evidence x →
        evidenceFibre oldCert.model oldCert.evidence x)
    (same_outcome_gap :
      ∀ x y, newCert.outcomeGap x y = oldCert.outcomeGap x y) :
    newCert.diameter ≤ oldCert.upper := by
  apply newCert.diameter_le_of_upper_bound oldCert.upper
  intro x y hx hy
  rw [same_outcome_gap x y]
  exact oldCert.upper_is_upper_bound x y
    (new_fibre_subset_old x hx) (new_fibre_subset_old y hy)

/--
If an old lower-bound witness remains in the new evidence fibre and the
outcome-gap function is unchanged, the old lower bound remains constructively
valid for the new fibre.
-/
theorem inherited_lower_witness {State EvidenceOld EvidenceNew : Type}
    (oldCert : DecisionCertificate State EvidenceOld)
    (newCert : DecisionCertificate State EvidenceNew)
    (old_witness_remains_admissible :
      ∀ x, evidenceFibre oldCert.model oldCert.evidence x →
        evidenceFibre newCert.model newCert.evidence x)
    (same_outcome_gap :
      ∀ x y, oldCert.outcomeGap x y = newCert.outcomeGap x y) :
    ∃ x y, evidenceFibre newCert.model newCert.evidence x ∧
      evidenceFibre newCert.model newCert.evidence y ∧
      oldCert.lower ≤ newCert.outcomeGap x y := by
  obtain ⟨x, y, hx, hy, hgap⟩ := oldCert.lower_witness
  refine ⟨x, y, old_witness_remains_admissible x hx,
    old_witness_remains_admissible y hy, ?_⟩
  rw [← same_outcome_gap x y]
  exact hgap

/--
CTR preservation theorem: under fibre coverage for the upper enclosure,
preservation of the old lower-bound witness, and an unchanged outcome metric,
both sides of the old decision interval remain valid for the new evidence
record.
-/
theorem inherited_bounds_sound {State EvidenceOld EvidenceNew : Type}
    (oldCert : DecisionCertificate State EvidenceOld)
    (newCert : DecisionCertificate State EvidenceNew)
    (new_fibre_subset_old :
      ∀ x, evidenceFibre newCert.model newCert.evidence x →
        evidenceFibre oldCert.model oldCert.evidence x)
    (old_witness_remains_admissible :
      ∀ x, evidenceFibre oldCert.model oldCert.evidence x →
        evidenceFibre newCert.model newCert.evidence x)
    (same_outcome_gap :
      ∀ x y, newCert.outcomeGap x y = oldCert.outcomeGap x y) :
    newCert.diameter ≤ oldCert.upper ∧
      (∃ x y, evidenceFibre newCert.model newCert.evidence x ∧
        evidenceFibre newCert.model newCert.evidence y ∧
        oldCert.lower ≤ newCert.outcomeGap x y) := by
  constructor
  · exact inherited_upper_bound oldCert newCert
      new_fibre_subset_old same_outcome_gap
  · exact inherited_lower_witness oldCert newCert
      old_witness_remains_admissible (fun x y => (same_outcome_gap x y).symm)

/-- An inherited PASS remains sound for the new evidence fibre. -/
theorem inherited_pass_sound {State EvidenceOld EvidenceNew : Type}
    (oldCert : DecisionCertificate State EvidenceOld)
    (newCert : DecisionCertificate State EvidenceNew)
    (new_fibre_subset_old :
      ∀ x, evidenceFibre newCert.model newCert.evidence x →
        evidenceFibre oldCert.model oldCert.evidence x)
    (same_outcome_gap :
      ∀ x y, newCert.outcomeGap x y = oldCert.outcomeGap x y)
    (old_pass : oldCert.upper ≤ oldCert.tolerance) :
    newCert.diameter ≤ oldCert.tolerance :=
  Nat.le_trans
    (inherited_upper_bound oldCert newCert
      new_fibre_subset_old same_outcome_gap)
    old_pass

/-- An inherited FAIL remains constructive if its witness remains admissible. -/
theorem inherited_fail_sound {State EvidenceOld EvidenceNew : Type}
    (oldCert : DecisionCertificate State EvidenceOld)
    (newCert : DecisionCertificate State EvidenceNew)
    (old_witness_remains_admissible :
      ∀ x, evidenceFibre oldCert.model oldCert.evidence x →
        evidenceFibre newCert.model newCert.evidence x)
    (same_outcome_gap :
      ∀ x y, oldCert.outcomeGap x y = newCert.outcomeGap x y)
    (old_fail : oldCert.tolerance < oldCert.lower) :
    ∃ x y, evidenceFibre newCert.model newCert.evidence x ∧
      evidenceFibre newCert.model newCert.evidence y ∧
      oldCert.tolerance < newCert.outcomeGap x y := by
  obtain ⟨x, y, hx, hy, hgap⟩ :=
    inherited_lower_witness oldCert newCert
      old_witness_remains_admissible same_outcome_gap
  exact ⟨x, y, hx, hy, Nat.lt_of_lt_of_le old_fail hgap⟩

end MovingSpaceFormal.AG
