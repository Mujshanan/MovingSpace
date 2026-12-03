import Mathlib

namespace RCColumnC1Probe

abbrev State := Rat

structure Adapter where
  run : State → State
  stepBound : Rat
  tolerance : Rat
  lipschitzConst : Rat

/-- Declared-bound honesty: the adapter's certified Lipschitz constant
    does not exceed its declared step bound. -/
def AdapterHonest (adapter : Adapter) : Prop :=
  adapter.lipschitzConst ≤ adapter.stepBound

/-- A magnitude estimate relative to the origin. This is distinct from
    the pairwise Lipschitz condition used in the C* characterization. -/
def MagnitudeBoundOn (D : State → Prop) (stepFn : State → State)
    (L tol : Rat) : Prop :=
  ∀ s, D s → |stepFn s| ≤ L * |s| + tol

def StepContractsByOn (D : State → Prop) (stepFn : State → State)
    (r : Rat) : Prop :=
  ∀ s, D s → D (stepFn s) → |stepFn s| + r ≤ |s|

inductive DomainTrace (D : State → Prop) (stepFn : State → State) :
    Nat → State → State → Prop
  | refl {s : State} (hs : D s) :
      DomainTrace D stepFn 0 s s
  | step {n : Nat} {s mid finish : State}
      (hs : D s)
      (h_next : D (stepFn s))
      (h_rest : DomainTrace D stepFn n (stepFn s) finish) :
      DomainTrace D stepFn (n + 1) s finish

theorem domainTrace_total_contraction
    {D : State → Prop} {stepFn : State → State}
    {n : Nat} {init mid : State}
    (h_trace : DomainTrace D stepFn n init mid)
    {r : Rat}
    (h_contract : StepContractsByOn D stepFn r) :
    |mid| + (n : Rat) * r ≤ |init| := by
  induction h_trace with
  | refl _hs =>
      simp
  | @step k s mid' finish hs h_next h_rest ih =>
      have h_step : |stepFn s| + r ≤ |s| :=
        h_contract s hs h_next
      have h_cast : ((k + 1 : Nat) : Rat) = (k : Rat) + 1 := by
        push_cast
        ring
      rw [h_cast]
      have h_mul : (k : Rat) * r + r = (k : Rat) * r + 1 * r := by
        ring
      linarith

theorem domainTrace_step_budget
    {D : State → Prop} {stepFn : State → State}
    {n : Nat} {init mid : State}
    (h_trace : DomainTrace D stepFn n init mid)
    {r : Rat} (h_pos : 0 < r)
    (h_contract : StepContractsByOn D stepFn r) :
    (n : Rat) ≤ |init| / r := by
  have h_total : |mid| + (n : Rat) * r ≤ |init| :=
    domainTrace_total_contraction h_trace h_contract
  have h_nonneg : 0 ≤ |mid| := abs_nonneg mid
  have h_mul : (n : Rat) * r ≤ |init| := by
    linarith
  exact (le_div_iff₀ h_pos).mpr h_mul

theorem stepContractsByOn_of_magnitude_bound
    {D : State → Prop} {stepFn : State → State}
    {adapter : Adapter} {s_min : Rat}
    (h_agree : ∀ s, D s → stepFn s = adapter.run s)
    (h_lower : ∀ s, D s → s_min ≤ |s|)
    (h_lip_lt_one : adapter.lipschitzConst < 1)
    (h_magnitude :
      MagnitudeBoundOn D adapter.run
        adapter.lipschitzConst adapter.tolerance) :
    StepContractsByOn D stepFn
      ((1 - adapter.lipschitzConst) * s_min - adapter.tolerance) := by
  intro s hs _hnext
  have h_eq : stepFn s = adapter.run s := h_agree s hs
  have h_run_le :
      |adapter.run s| ≤
        adapter.lipschitzConst * |s| + adapter.tolerance :=
    h_magnitude s hs
  have h_step_le :
      |stepFn s| ≤
        adapter.lipschitzConst * |s| + adapter.tolerance := by
    rw [h_eq]
    exact h_run_le
  have h_gap_nonneg : 0 ≤ 1 - adapter.lipschitzConst := by
    linarith [h_lip_lt_one]
  have h_diff_nonneg : 0 ≤ |s| - s_min := by
    have h_min : s_min ≤ |s| := h_lower s hs
    linarith
  have h_slack_nonneg :
      0 ≤ (1 - adapter.lipschitzConst) * (|s| - s_min) :=
    mul_nonneg h_gap_nonneg h_diff_nonneg
  have h_alg :
      (adapter.lipschitzConst * |s| + adapter.tolerance) +
          ((1 - adapter.lipschitzConst) * s_min - adapter.tolerance) =
        |s| - (1 - adapter.lipschitzConst) * (|s| - s_min) := by
    ring
  linarith

lemma floor_with_tol_pos
    {L s_min tol : Rat}
    (h_lip_lt_one : L < 1)
    (h_smin_pos : 0 < s_min)
    (h_tol_tight : tol < (1 - L) * s_min) :
    0 < (1 - L) * s_min - tol := by
  have h_gap_pos : 0 < 1 - L := by linarith
  have _h_prod_pos : 0 < (1 - L) * s_min :=
    mul_pos h_gap_pos h_smin_pos
  linarith

theorem domainTrace_step_budget_with_tol
    {D : State → Prop} {stepFn : State → State}
    {adapter : Adapter} {s_min : Rat}
    {n : Nat} {init mid : State}
    (h_agree : ∀ s, D s → stepFn s = adapter.run s)
    (h_lower : ∀ s, D s → s_min ≤ |s|)
    (h_lip_lt_one : adapter.lipschitzConst < 1)
    (h_smin_pos : 0 < s_min)
    (h_tol_tight :
      adapter.tolerance <
        (1 - adapter.lipschitzConst) * s_min)
    (h_magnitude :
      MagnitudeBoundOn D adapter.run
        adapter.lipschitzConst adapter.tolerance)
    (h_trace : DomainTrace D stepFn n init mid) :
    (n : Rat) ≤
      |init| /
        ((1 - adapter.lipschitzConst) * s_min -
          adapter.tolerance) := by
  have h_pos :
      0 < (1 - adapter.lipschitzConst) * s_min -
        adapter.tolerance :=
    floor_with_tol_pos h_lip_lt_one h_smin_pos h_tol_tight
  have h_contract :
      StepContractsByOn D stepFn
        ((1 - adapter.lipschitzConst) * s_min -
          adapter.tolerance) :=
    stepContractsByOn_of_magnitude_bound
      h_agree h_lower h_lip_lt_one h_magnitude
  exact domainTrace_step_budget h_trace h_pos h_contract

structure ColumnStiffnessSpec where
  kTan : Rat
  k0 : Rat
  sMin : Rat
  h_k0_pos : 0 < k0
  h_kTan_nonneg : 0 ≤ kTan
  h_kTan_lt_k0 : kTan < k0
  h_sMin_pos : 0 < sMin

def columnLipschitzRatio (spec : ColumnStiffnessSpec) : Rat :=
  spec.kTan / spec.k0

lemma columnLipschitzRatio_lt_one (spec : ColumnStiffnessSpec) :
    columnLipschitzRatio spec < 1 := by
  unfold columnLipschitzRatio
  exact (div_lt_one spec.h_k0_pos).mpr spec.h_kTan_lt_k0

def columnPostCertAdapter
    (runFn : State → State) (claimedStepBound tol : Rat)
    (spec : ColumnStiffnessSpec) : Adapter where
  run := runFn
  stepBound := claimedStepBound
  tolerance := tol
  lipschitzConst := columnLipschitzRatio spec

theorem columnPostCertAdapter_honest
    (runFn : State → State) (claimedStepBound tol : Rat)
    (spec : ColumnStiffnessSpec)
    (h_declared_honest :
      columnLipschitzRatio spec ≤ claimedStepBound) :
    AdapterHonest
      (columnPostCertAdapter runFn claimedStepBound tol spec) :=
  h_declared_honest

theorem rcColumn_postCert_step_budget
    {D : State → Prop} {stepFn : State → State}
    (spec : ColumnStiffnessSpec)
    (claimedStepBound tol : Rat)
    {n : Nat} {init mid : State}
    (h_declared_honest :
      columnLipschitzRatio spec ≤ claimedStepBound)
    (h_agree : ∀ s, D s →
      stepFn s =
        (columnPostCertAdapter stepFn claimedStepBound tol spec).run s)
    (h_lower : ∀ s, D s → spec.sMin ≤ |s|)
    (h_tol_tight :
      tol <
        (1 - columnLipschitzRatio spec) * spec.sMin)
    (h_magnitude : ∀ s, D s →
      |(columnPostCertAdapter stepFn claimedStepBound tol spec).run s| ≤
        columnLipschitzRatio spec * |s| + tol)
    (h_trace : DomainTrace D stepFn n init mid) :
    AdapterHonest
        (columnPostCertAdapter stepFn claimedStepBound tol spec) ∧
      (n : Rat) ≤
        |init| /
          ((1 - columnLipschitzRatio spec) * spec.sMin - tol) := by
  constructor
  · exact columnPostCertAdapter_honest
      stepFn claimedStepBound tol spec h_declared_honest
  · exact domainTrace_step_budget_with_tol
      (adapter := columnPostCertAdapter stepFn claimedStepBound tol spec)
      (s_min := spec.sMin)
      h_agree h_lower
      (columnLipschitzRatio_lt_one spec)
      spec.h_sMin_pos h_tol_tight h_magnitude h_trace

/-- Concrete post-certification map. The rational proof uses the exact
    multiplier 3/20. Its exponential interpretation is explained below. -/
def c1StepFn (s : State) : State :=
  (3 / 20 : Rat) * s

def c1Spec : ColumnStiffnessSpec where
  kTan := (3 / 20 : Rat)
  k0 := 1
  sMin := (1 / 10 : Rat)
  h_k0_pos := by norm_num
  h_kTan_nonneg := by norm_num
  h_kTan_lt_k0 := by norm_num
  h_sMin_pos := by norm_num

def c1ActiveDomain (s : State) : Prop :=
  (1 / 10 : Rat) ≤ |s| ∧ |s| ≤ 2

theorem c1_postCert_one_step_budget :
    (1 : Rat) ≤ (400 / 7 : Rat) := by
  have h_ratio_eq :
      columnLipschitzRatio c1Spec = (3 / 20 : Rat) := by
    simp [columnLipschitzRatio, c1Spec]
    norm_num
  have h0 : c1ActiveDomain 2 :=
    ⟨by norm_num, by norm_num⟩
  have h1_val : c1StepFn 2 = (3 / 10 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h1 : c1ActiveDomain (c1StepFn 2) := by
    rw [h1_val]
    exact ⟨by norm_num, by norm_num⟩
  have h_trace :
      DomainTrace c1ActiveDomain c1StepFn 1 2 (c1StepFn 2) :=
    DomainTrace.step h0 h1 (DomainTrace.refl h1)
  have h_result :
      AdapterHonest
          (columnPostCertAdapter c1StepFn (83 / 200) (1 / 20) c1Spec) ∧
        (1 : Rat) ≤
          |(2 : Rat)| /
            ((1 - columnLipschitzRatio c1Spec) * c1Spec.sMin -
              (1 / 20 : Rat)) := by
    refine rcColumn_postCert_step_budget
      (spec := c1Spec)
      (claimedStepBound := (83 / 200 : Rat))
      (tol := (1 / 20 : Rat))
      ?h_honest ?h_agree ?h_lower ?h_tol_tight ?h_magnitude h_trace
    · rw [h_ratio_eq]
      norm_num
    · intro s _hs
      rfl
    · intro s hs
      exact hs.1
    · rw [h_ratio_eq]
      simp [c1Spec]
      norm_num
    · intro s _hs
      simp only [columnPostCertAdapter, c1StepFn, h_ratio_eq]
      have h_abs :
          |(3 / 20 : Rat) * s| =
            (3 / 20 : Rat) * |s| := by
        rw [abs_mul]
        norm_num
      rw [h_abs]
      norm_num
  have h_bound := h_result.2
  have h_eval :
      |(2 : Rat)| /
          ((1 - columnLipschitzRatio c1Spec) * c1Spec.sMin -
            (1 / 20 : Rat)) =
        (400 / 7 : Rat) := by
    rw [h_ratio_eq]
    simp [c1Spec]
    norm_num
  linarith

theorem c1_two_step_exits_domain :
    ¬ c1ActiveDomain (c1StepFn (c1StepFn 2)) := by
  intro h
  have hval :
      c1StepFn (c1StepFn 2) = (9 / 200 : Rat) := by
    simp [c1StepFn]
    norm_num
  rw [hval] at h
  norm_num at h

def c1Spec2 : ColumnStiffnessSpec where
  kTan := (3 / 20 : Rat)
  k0 := 1
  sMin := (1 / 100 : Rat)
  h_k0_pos := by norm_num
  h_kTan_nonneg := by norm_num
  h_kTan_lt_k0 := by norm_num
  h_sMin_pos := by norm_num

def c1ActiveDomain2 (s : State) : Prop :=
  (1 / 100 : Rat) ≤ |s| ∧ |s| ≤ 2

theorem c1_postCert_two_step_budget :
    (2 : Rat) ≤ (4000 / 7 : Rat) := by
  have h_ratio_eq :
      columnLipschitzRatio c1Spec2 = (3 / 20 : Rat) := by
    simp [columnLipschitzRatio, c1Spec2]
    norm_num
  have h0 : c1ActiveDomain2 2 :=
    ⟨by norm_num, by norm_num⟩
  have h1_val : c1StepFn 2 = (3 / 10 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h1 : c1ActiveDomain2 (c1StepFn 2) := by
    rw [h1_val]
    exact ⟨by norm_num, by norm_num⟩
  have h2_val :
      c1StepFn (c1StepFn 2) = (9 / 200 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h2 : c1ActiveDomain2 (c1StepFn (c1StepFn 2)) := by
    rw [h2_val]
    exact ⟨by norm_num, by norm_num⟩
  have h_trace :
      DomainTrace c1ActiveDomain2 c1StepFn 2 2
        (c1StepFn (c1StepFn 2)) :=
    DomainTrace.step h0 h1
      (DomainTrace.step h1 h2 (DomainTrace.refl h2))
  have h_result :
      AdapterHonest
          (columnPostCertAdapter c1StepFn (83 / 200) (1 / 200) c1Spec2) ∧
        (2 : Rat) ≤
          |(2 : Rat)| /
            ((1 - columnLipschitzRatio c1Spec2) * c1Spec2.sMin -
              (1 / 200 : Rat)) := by
    refine rcColumn_postCert_step_budget
      (spec := c1Spec2)
      (claimedStepBound := (83 / 200 : Rat))
      (tol := (1 / 200 : Rat))
      ?h_honest ?h_agree ?h_lower ?h_tol_tight ?h_magnitude h_trace
    · rw [h_ratio_eq]
      norm_num
    · intro s _hs
      rfl
    · intro s hs
      exact hs.1
    · rw [h_ratio_eq]
      simp [c1Spec2]
      norm_num
    · intro s _hs
      simp only [columnPostCertAdapter, c1StepFn, h_ratio_eq]
      have h_abs :
          |(3 / 20 : Rat) * s| =
            (3 / 20 : Rat) * |s| := by
        rw [abs_mul]
        norm_num
      rw [h_abs]
      norm_num
  have h_bound := h_result.2
  have h_eval :
      |(2 : Rat)| /
          ((1 - columnLipschitzRatio c1Spec2) * c1Spec2.sMin -
            (1 / 200 : Rat)) =
        (4000 / 7 : Rat) := by
    rw [h_ratio_eq]
    simp [c1Spec2]
    norm_num
  linarith

theorem c1_three_step_exits_domain :
    ¬ c1ActiveDomain2
      (c1StepFn (c1StepFn (c1StepFn 2))) := by
  intro h
  have hval :
      c1StepFn (c1StepFn (c1StepFn 2)) =
        (27 / 4000 : Rat) := by
    simp [c1StepFn]
    norm_num
  rw [hval] at h
  norm_num at h

def c1Spec3 : ColumnStiffnessSpec where
  kTan := (3 / 20 : Rat)
  k0 := 1
  sMin := (1 / 200 : Rat)
  h_k0_pos := by norm_num
  h_kTan_nonneg := by norm_num
  h_kTan_lt_k0 := by norm_num
  h_sMin_pos := by norm_num

def c1ActiveDomain3 (s : State) : Prop :=
  (1 / 200 : Rat) ≤ |s| ∧ |s| ≤ 2

theorem c1_postCert_three_step_budget :
    (3 : Rat) ≤ (8000 / 7 : Rat) := by
  have h_ratio_eq :
      columnLipschitzRatio c1Spec3 = (3 / 20 : Rat) := by
    simp [columnLipschitzRatio, c1Spec3]
    norm_num
  have h0 : c1ActiveDomain3 2 :=
    ⟨by norm_num, by norm_num⟩
  have h1_val : c1StepFn 2 = (3 / 10 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h1 : c1ActiveDomain3 (c1StepFn 2) := by
    rw [h1_val]
    exact ⟨by norm_num, by norm_num⟩
  have h2_val :
      c1StepFn (c1StepFn 2) = (9 / 200 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h2 : c1ActiveDomain3 (c1StepFn (c1StepFn 2)) := by
    rw [h2_val]
    exact ⟨by norm_num, by norm_num⟩
  have h3_val :
      c1StepFn (c1StepFn (c1StepFn 2)) =
        (27 / 4000 : Rat) := by
    simp [c1StepFn]
    norm_num
  have h3 :
      c1ActiveDomain3
        (c1StepFn (c1StepFn (c1StepFn 2))) := by
    rw [h3_val]
    exact ⟨by norm_num, by norm_num⟩
  have h_trace :
      DomainTrace c1ActiveDomain3 c1StepFn 3 2
        (c1StepFn (c1StepFn (c1StepFn 2))) :=
    DomainTrace.step h0 h1
      (DomainTrace.step h1 h2
        (DomainTrace.step h2 h3 (DomainTrace.refl h3)))
  have h_result :
      AdapterHonest
          (columnPostCertAdapter c1StepFn (83 / 200) (1 / 400) c1Spec3) ∧
        (3 : Rat) ≤
          |(2 : Rat)| /
            ((1 - columnLipschitzRatio c1Spec3) * c1Spec3.sMin -
              (1 / 400 : Rat)) := by
    refine rcColumn_postCert_step_budget
      (spec := c1Spec3)
      (claimedStepBound := (83 / 200 : Rat))
      (tol := (1 / 400 : Rat))
      ?h_honest ?h_agree ?h_lower ?h_tol_tight ?h_magnitude h_trace
    · rw [h_ratio_eq]
      norm_num
    · intro s _hs
      rfl
    · intro s hs
      exact hs.1
    · rw [h_ratio_eq]
      simp [c1Spec3]
      norm_num
    · intro s _hs
      simp only [columnPostCertAdapter, c1StepFn, h_ratio_eq]
      have h_abs :
          |(3 / 20 : Rat) * s| =
            (3 / 20 : Rat) * |s| := by
        rw [abs_mul]
        norm_num
      rw [h_abs]
      norm_num
  have h_bound := h_result.2
  have h_eval :
      |(2 : Rat)| /
          ((1 - columnLipschitzRatio c1Spec3) * c1Spec3.sMin -
            (1 / 400 : Rat)) =
        (8000 / 7 : Rat) := by
    rw [h_ratio_eq]
    simp [c1Spec3]
    norm_num
  linarith

end RCColumnC1Probe
