import MovingSpaceFormal.AG.Examples
import MovingSpaceFormal.AG.Fibre

/-!
Axiom audit for the first AG decision theorem layer.
The expected output is limited to standard Lean core axioms; in particular,
no sorryAx, Classical.choice or project-defined axiom is permitted.
These commands are intentionally part of the imported build so the audit
appears in the Lean CI log.
-/

#print axioms MovingSpaceFormal.AG.pass_sound
#print axioms MovingSpaceFormal.AG.fail_sound
#print axioms MovingSpaceFormal.AG.abstain_not_certified
#print axioms MovingSpaceFormal.AG.classify_complete

#print axioms MovingSpaceFormal.AG.Examples.pass_example
#print axioms MovingSpaceFormal.AG.Examples.fail_example
#print axioms MovingSpaceFormal.AG.Examples.abstain_example
#print axioms MovingSpaceFormal.AG.Examples.fail_example_witness

#print axioms MovingSpaceFormal.AG.mem_evidenceFibre_iff
#print axioms MovingSpaceFormal.AG.fibre_member_physically_admissible
#print axioms MovingSpaceFormal.AG.fibre_member_evidence_compatible
#print axioms MovingSpaceFormal.AG.fibre_nonempty_of_witness
#print axioms MovingSpaceFormal.AG.empty_fibre_iff
