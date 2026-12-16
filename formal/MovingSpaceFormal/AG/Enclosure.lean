import MovingSpaceFormal.AG.Decision

namespace MovingSpaceFormal.AG

/-- Absolute difference for natural-number outcomes. -/
def natOutcomeGap (a b : Nat) : Nat :=
  if a ≤ b then b - a else a - b

/--
If both outcomes lie in the nonnegative interval [0, cap], their absolute
difference is at most cap.
-/
theorem natOutcomeGap_le_of_bounded {a b cap : Nat}
    (ha : a ≤ cap) (hb : b ≤ cap) :
    natOutcomeGap a b ≤ cap := by
  unfold natOutcomeGap
  by_cases hab : a ≤ b
  · rw [if_pos hab]
    exact Nat.le_trans (Nat.sub_le b a) hb
  · rw [if_neg hab]
    exact Nat.le_trans (Nat.sub_le a b) ha

/--
GHRS-SCALE enclosure lemma: a uniform upper enclosure of the scalar decision
outcome over the entire evidence fibre induces a valid upper bound on the
fibre's outcome diameter.

This is a coarse [0, cap] enclosure. Tighter interval-width and sensitivity
enclosures can be added without changing the decision theorem.
-/
theorem diameter_le_of_uniform_outcome_bound
    {State Evidence : Type}
    (c : DecisionCertificate State Evidence)
    (outcome : State → Nat)
    (gap_matches_outcome :
      ∀ x y, c.outcomeGap x y =
        natOutcomeGap (outcome x) (outcome y))
    (cap : Nat)
    (outcome_uniformly_bounded :
      ∀ x, evidenceFibre c.model c.evidence x → outcome x ≤ cap) :
    c.diameter ≤ cap := by
  apply c.diameter_le_of_upper_bound cap
  intro x y hx hy
  rw [gap_matches_outcome x y]
  exact natOutcomeGap_le_of_bounded
    (outcome_uniformly_bounded x hx)
    (outcome_uniformly_bounded y hy)

end MovingSpaceFormal.AG
