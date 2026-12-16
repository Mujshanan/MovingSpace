# Abstinence Geometry: Top-Down Proof Specification

**Status:** research specification; not Lean-verified and not an implementation claim.  
**Branch:** research/ag-top-down-proof-spec  
**Scope:** compositional soundness contract for AG with ASTT, ATTS, ROM, GHRS-SCALE, CAL and CTR.

## 1. Objective and ownership

Prove that every authoritative engineering verdict is justified by the declared physical admissibility conditions, evidence, decision function, tolerance and verified computational bounds.

AG supplies the mathematical semantics; it is not another runtime, certificate registry or gate engine.

- **ASTT:** admissible state transitions, cross-mechanism compatibility and evidence dependencies.
- **ATTS:** inference-time computation allocation and statistically calibrated proposals. Statistical guarantees remain explicitly probabilistic.
- **ROM:** reduced-order proposals and, only where justified, certified approximation-error enclosures.
- **GHRS-SCALE:** decision-bound construction/refinement, computational budgets and AG gate execution.
- **CAL:** independent verification of certificate claims and sole authority for the assurance verdict.
- **CTR:** certificate inheritance, correction, reset and refusal.
- **Tessera:** workflow orchestration and human approval; it does not establish mathematical truth.

## 2. Decision contract

Let X be a candidate state space; P(x) physical admissibility; C_E(x) compatibility with evidence E; F_d : X → ℝ the declared scalar decision outcome; and ε ≥ 0 the tolerance.

Define the evidence-compatible physical fibre:

[
\mathcal F_E=\{x\in X:P(x)\land C_E(x)\}.
]

The fibre must be nonempty for an ordinary AG verdict. An empty fibre is a distinct invalid/inconsistent-evidence state, not PASS, FAIL or ordinary ABSTAIN.

Define:

[
D_E=\sup_{x_1,x_2\in\mathcal F_E}|F_d(x_1)-F_d(x_2)|.
]

The diameter may be unbounded. A finite upper certificate requires a proof that the relevant outcome range is bounded.

A certificate provides L_E,U_E in the extended nonnegative reals such that:

[
0\le L_E\le D_E\le U_E.
]

The verdict is:

[
\operatorname{verdict}(L_E,U_E,\varepsilon)=
\begin{cases}
\mathrm{PASS},&U_E\le\varepsilon,\\
\mathrm{FAIL},&L_E>\varepsilon,\\
\mathrm{ABSTAIN},&L_E\le\varepsilon<U_E.
\end{cases}
]

A FAIL certificate must provide two states x₁,x₂ in the same fibre with a rigorously established outcome gap greater than ε. A sampled pair without admissibility proof is not a valid witness.

## 3. AG-THM-001 — End-to-end decision soundness

**Theorem.** Suppose:

1. The fibre is nonempty.
2. Every state used in enclosure and witness arguments is proved to belong to the evidence-compatible physical fibre.
3. The certificate establishes L_E ≤ D_E ≤ U_E.
4. CAL validates certificate identity, scope, assumptions, proof/evidence references and verdict derivation.
5. The certificate is current under ASTT/CTR dependency rules.

Then:

- CAL PASS implies D_E ≤ ε.
- CAL FAIL implies there exist two physically admissible, evidence-compatible states whose outcomes differ by more than ε.
- CAL ABSTAIN means the available certified bounds establish neither D_E ≤ ε nor D_E > ε. It does not assert that the underlying proposition is false, undecidable, or mathematically between the thresholds.

**Proof.**

PASS: U_E ≤ ε and D_E ≤ U_E, hence D_E ≤ ε.

FAIL: the validated witness pair belongs to F_E × F_E and has gap w_E > ε. By the definition of supremum, D_E ≥ w_E > ε.

ABSTAIN: L_E ≤ ε < U_E. The lower bound does not establish a violation, and the upper bound does not establish sufficiency. No stronger conclusion follows from this certificate.

Therefore the three verdicts are sound relative to the declared decision contract. QED.

**Scope restriction:** this theorem certifies the diameter/sufficiency claim for F_d. It does not by itself certify structural safety, code compliance, model adequacy or professional approval. Those require separate decision predicates and evidence obligations.

## 4. Lemma obligations and subsystem ownership

### AG-L01 — Admissible-state soundness (ASTT)

Every state admitted to F_E satisfies all mandatory physical constraints and cross-mechanism compatibility constraints. A product of individually admissible geometry, material, load and boundary-condition sets is not automatically a physically admissible joint state.

### AG-L02 — Evidence-fibre soundness (ASTT + CAL)

Every state represented by the certified fibre is consistent with the declared evidence, observation semantics, uncertainty bounds and provenance. Missing, contradictory or unbounded evidence must not be silently converted into exact constraints.

### AG-L03 — Upper-enclosure soundness (GHRS-SCALE + solver/ROM evidence)

The enclosure covers every state in F_E, not merely sampled states, training data, ROM query points or converged solver runs.

A sufficient scalar construction is a certified range enclosure:

[
F_d(\mathcal F_E)\subseteq[a_E,b_E],
\qquad U_E=b_E-a_E.
]

The proof must establish coverage of the entire fibre and valid arithmetic/error propagation.

### AG-L04 — Lower-witness soundness (GHRS-SCALE + ASTT + CAL)

Every FAIL witness consists of two jointly admissible, evidence-compatible states, with independently checked outcome evaluations and a rigorously established gap greater than ε.

### AG-L05 — Approximation transfer (ROM + GHRS-SCALE)

If a ROM returns F̂_d(x) and a certified uniform error bound

[
|F_d(x)-\widehat F_d(x)|\le\eta(x)
]

holds for every x in a covered region, then a valid outcome enclosure may be propagated into the AG upper bound.

Empirical validation error, average error, test-set accuracy or an unqualified conformal interval is not a deterministic uniform error bound.

### AG-L06 — Statistical proposal separation (ATTS)

ATTS may prioritize candidate states, regions, solver calls or measurements. A conformal/statistical guarantee must record its sampling assumptions, exchangeability conditions, confidence level and target population.

It cannot be promoted to a deterministic all-states guarantee unless a separate theorem justifies that transfer. ATTS output alone cannot authorize CAL PASS.

### AG-L07 — Certificate verification (CAL)

CAL checks at least:

- decision identity, claim scope and tolerance;
- state/evidence/model/solver/verifier identities;
- admissibility and compatibility proof references;
- upper-bound coverage proof and arithmetic;
- lower-witness membership and outcome gap, when FAIL is claimed;
- assumptions, unsupported cases and statistical qualifications;
- verdict consistency with the bound inequalities;
- certificate freshness and authorization.

A hash proves identity/integrity of bytes, not truth of mathematical claims. CAL must validate the referenced proof or independently execute the registered verifier.

### AG-L08 — Certificate preservation (ASTT + CTR + CAL)

A prior certificate may be inherited only if a verified dependency-preservation argument establishes that its admissible domain, evidence semantics, decision function, bounds, tolerance and proof assumptions remain valid.

Otherwise CTR must require recertification or withdraw/refuse reuse. A changed hash triggers dependency analysis but does not necessarily invalidate every certificate; unchanged hashes alone are also insufficient if external assumptions changed.

## 5. AG-THM-002 — Sound evidence-acquisition closure

Let A be available acquisition actions. Each action a has cost C(a) and a set Z(a,E) of possible observations consistent with the current fibre.

Define:

[
\mathcal A_{\mathrm{close}}=
\left\{a\in\mathcal A:
\forall z\in Z(a,E),\text{a valid post-action certificate has }U_{E\cup\{z\}}\le\varepsilon
\right\}.
]

If this set is nonempty, costs are well-founded and a minimum is attained, then:

[
a^*\in\arg\min_{a\in\mathcal A_{\mathrm{close}}}C(a)
]

is a least-cost action among available actions that guarantee PASS closure.

This is conditional; it does not prove that a closure action exists. If no action guarantees closure, a sequential policy may instead minimize expected or worst-case cost, with its guarantee and stopping conditions stated separately.

## 6. AG-THM-003 — Safe certificate inheritance

Let certificate C_E establish L_E ≤ D_E ≤ U_E. For a changed evidence/model state E', inheritance is sound if a verified preservation map establishes:

1. Every new admissible state is within the old certificate's covered domain, or is covered by a proved extension.
2. The decision function is unchanged or its transformation is included in the proof.
3. The old enclosure and witness claims remain valid.
4. The tolerance and claim scope remain applicable.
5. No invalidated dependency is hidden by an unchanged top-level artifact identifier.

Then the old bounds remain valid for E'. Otherwise inheritance is forbidden pending recertification.

## 7. Certificate contract

A minimum certificate record binds:

- schema/version, decision and claim scope;
- tolerance and units;
- physical-state and admissibility specification;
- evidence set and observation semantics;
- model/constitutive-law versions;
- solver, ROM and verifier identities;
- domain coverage and approximation-error assumptions;
- L_E,U_E, witness references and enclosure proof references;
- verdict and CAL verification result;
- dependency graph and ASTT/CTR lifecycle state;
- statistical claims separately labelled with confidence and assumptions;
- human approval as a separate status, never conflated with CAL PASS.

Canonical hashes and signatures bind the record to exact artifacts. They do not replace semantic validation.

## 8. Lean formalization plan and current status

The initial Lean implementation is in `formal/MovingSpaceFormal/AG/` and uses Lean 4.19 without Mathlib.

Implemented modules:

1. `Fibre.lean`: `EvidenceModel`, the joint physical/evidence-compatible fibre, membership projections, nonemptiness from a witness and an empty-fibre equivalence.
2. `Decision.lean`: `DecisionCertificate` is parameterized by an `EvidenceModel` and evidence record. Its admissible domain is the evidence fibre, not an unrelated predicate. The diameter is characterized as the least natural-number upper bound of all outcome gaps on that fibre. A constructive pair witnesses the lower bound. PASS, FAIL, ABSTAIN and verdict completeness are proved.
3. `Examples.lean`: finite two-state fixtures exercise all three verdicts; the FAIL witness belongs to the same evidence fibre.
4. `Reuse.lean`: proves upper-bound preservation under fibre inclusion, lower-witness preservation under witness admissibility, the combined CTR inheritance theorem, and exact diameter monotonicity/equality under fibre refinement/equivalence.
5. `Enclosure.lean`: proves that a uniform scalar-outcome interval over the complete evidence fibre bounds the diameter by the interval width.
6. `Acquisition.lean`: defines a post-observation evidence-action contract and proves robust closure if every possible observation yields a post-action interval within tolerance.
7. `AxiomAudit.lean`: emits the axiom dependencies of the formal results during CI.

The pinned `leanprover/lean4:v4.19.0` GitHub Actions build and direct axiom report have passed on the research branch. The four core decision theorems, five fibre lemmas, seven CTR/refinement theorems and the coarse enclosure theorem report no axiom dependencies. The interval-width and robust acquisition-closure theorems depend on standard Lean `propext` and `Quot.sound` through the `omega` tactic. The concrete verdict fixtures report only Lean's standard `propext` dependency. No `sorryAx`, `Classical.choice` or project-defined axiom appears in the audited declarations.

Build and audit commands, from `formal/`:

```sh
lake build MovingSpaceFormal
lake env lean MovingSpaceFormal/AG/AxiomAudit.lean
```

The finite `Bool` model is a logical contract test, not an engineering validation. The current development uses `Nat`; it does not yet formalize general real-valued or unbounded diameters, continuous state spaces, FEM/ROM enclosures, statistical ATTS guarantees or CAL certificate verification. The current CTR theorem covers abstract fibre-inclusion and witness-preservation conditions; connecting those conditions to actual ASTT dependency graphs and CAL-signed certificate records remains open.

Do not use `sorry`, project axioms standing in for engineering claims, or unverified imported theorem statements. Preserve the current passing build as a rollback point.

## 9. Explicit non-goals and failure cases

- Empty/inconsistent fibre: invalid evidence/model contract, not ordinary ABSTAIN.
- Unbounded outcome diameter: no finite PASS upper bound.
- Failed solver convergence: not automatically a physical FAIL.
- Sampled witness without admissibility proof: invalid FAIL witness.
- ROM empirical accuracy without certified error: proposal only.
- Conformal coverage without applicable assumptions: statistical claim only.
- Stale or dependency-mismatched certificate: cannot be inherited.
- CAL PASS: assurance of the declared claim only, not code compliance or professional sign-off.

## 10. Acceptance criteria

AG-THM-001 is accepted only when:

- the abstract theorem is compiler-checked;
- no sorry or unjustified axioms occur in its proof dependency closure;
- empty-fibre and invalid-certificate paths are explicitly represented;
- PASS, FAIL and ABSTAIN have separate theorem cases and tests/examples;
- a finite-dimensional nontrivial fibre demonstrates a valid enclosure and constructive FAIL witness;
- CAL validates the same claim scope and artifact identities;
- the proof report distinguishes theorem-level verification from solver qualification and engineering validation.

AG-THM-002 and AG-THM-003 remain separate results and must not be claimed as consequences of AG-THM-001.
