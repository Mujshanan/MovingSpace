import MovingSpaceFormal.AG.Decision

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
