namespace MovingSpaceFormal
namespace GHRS

/--
The formal core uses Nat resource quantities. This is a discrete
resource instance of GHRS; it does not claim to formalize arbitrary
real-valued resource models.
-/
inductive State (P : Type u) where
  | live : P → Nat → Nat → State P
  | abstain : State P
  deriving DecidableEq

structure Config (P : Type u) where
  progress : P → P → Prop
  compatible : P → P → Prop
  verified : P → P → Prop
  horizon : Nat
  driftBudget : Nat
  margin : P → Nat
  horizonCost : P → Nat
  driftCost : P → Nat

def nextSlack (C : Config P) (u : P) (s : Nat) : Nat :=
  min (s - C.margin u) (C.horizon - C.horizonCost u)

def nextDrift (C : Config P) (u : P) (w : Nat) : Nat :=
  w + C.driftCost u

def Checks (C : Config P) (r : P → P) (u : P)
    (s w : Nat) : Prop :=
  C.progress u (r u) ∧
  C.compatible u (r u) ∧
  C.verified u (r u) ∧
  C.margin u ≤ s ∧
  C.horizonCost u ≤ C.horizon ∧
  nextDrift C u w ≤ C.driftBudget

/-- One GHRS revision. Bottom is absorbing. -/
def step (C : Config P) (r : P → P) : State P → State P
  | .abstain => .abstain
  | .live u s w =>
      if Checks C r u s w then
        .live (r u) (nextSlack C u s) (nextDrift C u w)
      else
        .abstain

@[simp] theorem step_abstain (C : Config P) (r : P → P) :
    step C r .abstain = .abstain := rfl

/-- Exact one-step characterization of a surviving revision. -/
theorem step_live_iff (C : Config P) (r : P → P)
    (u : P) (s w : Nat) :
    step C r (.live u s w) =
      .live (r u) (nextSlack C u s) (nextDrift C u w)
      ↔ Checks C r u s w := by
  simp [step]

/-- A failed gate, verification, slack, horizon, or drift check abstains. -/
theorem step_failed (C : Config P) (r : P → P)
    (u : P) (s w : Nat) (h : ¬ Checks C r u s w) :
    step C r (.live u s w) = .abstain := by
  simp [step, h]

/-- Executing any finite revision list from bottom remains at bottom. -/
def run (C : Config P) : List (P → P) → State P → State P
  | [], st => st
  | r :: rs, st => run C rs (step C r st)

theorem run_abstain_absorbing (C : Config P)
    (rs : List (P → P)) :
    run C rs .abstain = .abstain := by
  induction rs with
  | nil => rfl
  | cons r rs ih => simp [run, step, ih]

/--
Conservative reserve comparison. The encoded reserve is no larger
than the concrete reserve when encoded costs are upper bounds and
encoded initial reserve/horizon are lower bounds.
-/
theorem encoded_reserve_le_concrete
    (s q H HW delta margin gamma horizonCost : Nat)
    (hs : s ≤ q)
    (hH : H ≤ HW)
    (hdelta : margin ≤ delta)
    (hgamma : horizonCost ≤ gamma) :
    min (s - delta) (H - gamma) ≤
      min (q - margin) (HW - horizonCost) := by
  exact min_le_min (by omega) (by omega)

/-- Encoded cumulative drift is an upper bound on concrete drift. -/
theorem encoded_drift_ge_concrete
    (w d kappa drift : Nat)
    (hw : d ≤ w)
    (hcost : drift ≤ kappa) :
    d + drift ≤ w + kappa := by
  omega

/-- An encoded budget pass implies the concrete budget pass. -/
theorem concrete_drift_budget
    (d w B BW : Nat)
    (hdw : d ≤ w)
    (hpass : w ≤ B)
    (hbudget : B ≤ BW) :
    d ≤ BW := by
  exact le_trans hdw (le_trans hpass hbudget)

/-- A GHRS horizon/slack pass implies non-negative concrete reserve. -/
theorem concrete_reserve_nonnegative
    (encodedReserve concreteReserve : Nat)
    (hdom : encodedReserve ≤ concreteReserve)
    (hpass : 0 ≤ encodedReserve) :
    0 ≤ concreteReserve := by
  omega

end GHRS
end MovingSpaceFormal
