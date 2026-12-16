namespace MovingSpaceFormal.AG

/--
A mechanism-aware model separates physical admissibility from compatibility
with a particular evidence record. The compatibility predicate may encode
couplings between geometry, material, loading, boundary conditions, history
and other mechanisms; it need not be a Cartesian product.
-/
structure EvidenceModel (State Evidence : Type) where
  physicallyAdmissible : State → Prop
  evidenceCompatible : Evidence → State → Prop

/-- The physical, evidence-compatible fibre associated with evidence e. -/
def evidenceFibre {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) : State → Prop :=
  fun x => model.physicallyAdmissible x ∧ model.evidenceCompatible e x

/-- Membership in the evidence fibre is exactly joint physical/evidence validity. -/
theorem mem_evidenceFibre_iff {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) (x : State) :
    evidenceFibre model e x ↔
      model.physicallyAdmissible x ∧ model.evidenceCompatible e x := by
  rfl

/-- Every fibre member satisfies physical admissibility. -/
theorem fibre_member_physically_admissible {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) (x : State)
    (hx : evidenceFibre model e x) :
    model.physicallyAdmissible x :=
  hx.1

/-- Every fibre member is compatible with the declared evidence. -/
theorem fibre_member_evidence_compatible {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) (x : State)
    (hx : evidenceFibre model e x) :
    model.evidenceCompatible e x :=
  hx.2

/-- A concrete member proves that the evidence-compatible fibre is nonempty. -/
theorem fibre_nonempty_of_witness {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) (x : State)
    (hx : evidenceFibre model e x) :
    ∃ y, evidenceFibre model e y :=
  ⟨x, hx⟩

/-- An empty fibre is equivalent to the absence of any jointly admissible state. -/
theorem empty_fibre_iff {State Evidence : Type}
    (model : EvidenceModel State Evidence) (e : Evidence) :
    (¬ ∃ x, evidenceFibre model e x) ↔
      ∀ x, ¬ (model.physicallyAdmissible x ∧
        model.evidenceCompatible e x) := by
  constructor
  · intro h x hx
    exact h ⟨x, hx⟩
  · intro h hx
    rcases hx with ⟨x, hx⟩
    exact h x hx

end MovingSpaceFormal.AG
