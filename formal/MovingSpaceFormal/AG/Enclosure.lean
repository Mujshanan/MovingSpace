import Lean.Elab.Tactic.Omega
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
A two-sided interval enclosure is sharper than a zero-based cap: if both
outcomes lie in [lower, upper], their absolute difference is at most the
interval width.
-/
theorem natOutcomeGap_le_interval_width
    {a b lower upper : Nat}
    (hlo : lower ≤ upper)
    (ha₁ : lower ≤ a) (ha₂ : a ≤ upper)
    (hb₁ : lower ≤ b) (hb₂ : b ≤ upper) :
    natOutcomeGap a b ≤ upper - lower := by
  unfold natOutcomeGap
  by_cases hab : a ≤ b
  · simp [natOutcomeGap, hab]
    omega
  · simp [natOutcomeGap, hab]
    omega

/--
GHRS-SCALE enclosure lemma: a uniform upper enclosure of the scalar decision
outcome over the entire evidence fibre induces a valid upper bound on the
fibre's outcome diameter.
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

/--
A certified two-sided outcome enclosure over the complete evidence fibre
induces a fibre-diameter upper bound equal to the enclosure width. This is
the abstract interface expected from a qualified FEM/ROM/solver enclosure.
-/
theorem diameter_le_of_uniform_outcome_interval
    {State Evidence : Type}
    (c : DecisionCertificate State Evidence)
    (outcome : State → Nat)
    (gap_matches_outcome :
      ∀ x y, c.outcomeGap x y =
        natOutcomeGap (outcome x) (outcome y))
    (lower upper : Nat)
    (hlo : lower ≤ upper)
    (outcome_in_interval :
      ∀ x, evidenceFibre c.model c.evidence x →
        lower ≤ outcome x ∧ outcome x ≤ upper) :
    c.diameter ≤ upper - lower := by
  apply c.diameter_le_of_upper_bound (upper - lower)
  intro x y hx hy
  rw [gap_matches_outcome x y]
  obtain ⟨hxa, hxb⟩ := outcome_in_interval x hx
  obtain ⟨hya, hyb⟩ := outcome_in_interval y hy
  exact natOutcomeGap_le_interval_width hlo hxa hxb hya hyb

end MovingSpaceFormal.AG
