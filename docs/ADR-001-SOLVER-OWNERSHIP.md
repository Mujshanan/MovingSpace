# ADR-001: Numerical solver and assurance boundaries

- **Status:** Proposed
- **Date:** 2026-12-10
- **Decision owners:** MovingSpace, CAL, and Tessera maintainers
- **Scope:** Repository ownership and runtime boundaries for numerical structural workflows

## Context

The projects need production numerical calculations, independent numerical references, and deterministic assurance without coupling the assurance engine to a particular solver or research package.

The current MovingSpace architecture explicitly describes a solver-independent sensitivity-analysis and verification layer. It accepts algebraic or variational data from callers; it is not intended to become a general-purpose finite-element solver. This ADR preserves that scope while clarifying where solver adapters and benchmark references belong.

## Decision

### 1. Production solver ownership

Production solvers remain separate solver implementations or upstream solver projects. Examples include OpenSeesPy and other FEM backends.

MovingSpace may provide optional adapters, input preparation, result normalization, benchmark drivers, and research-specific solver integrations. It must not absorb or fork a general-purpose FEM solver merely to make the first benchmark work.

A solver adapter must be optional: importing or using the core MovingSpace mathematical interfaces must not require OpenSeesPy, a commercial FEM package, or CAL.

### 2. MovingSpace ownership

MovingSpace owns research mathematics and numerical verification related to parameter-dependent and moving finite-element/Galerkin spaces, including:

- geometry maps, pullbacks, operators, loads, supports, lifts, and trial-space motion;
- state and directional-sensitivity formulations;
- algebraic manufactured problems and independently assembled reference calculations;
- solver adapters and benchmark drivers needed to test the research questions;
- sensitivity estimators, fidelity studies, refinement studies, and formal Lean developments.

MovingSpace may contain a small direct-stiffness reference implementation for a benchmark when it is independently assembled and deliberately limited in scope. Such a reference is not automatically independent merely because it is in a different module or repository.

### 3. CAL ownership

CAL owns solver-independent assurance and evidence handling:

- contract and schema validation;
- evidence integrity, provenance, and hash binding;
- verification lifecycle and invalidation decisions;
- explicit PASS, FAIL, and ABSTAIN handling under a declared contract;
- deterministic policy execution and audit records.

CAL must not import MovingSpace, OpenSeesPy, or a structural FEM backend as a runtime dependency. CAL consumes evidence and evaluates it against a supplied, versioned contract. It does not calculate structural response or independently establish the correctness of a solver's numerical method.

### 4. Tessera ownership

Tessera owns engineering workflow and user-facing orchestration:

- model and project lifecycle;
- solver selection and dispatch;
- calls to MovingSpace adapters and external solver backends;
- CAL contract/evidence submission and result presentation;
- code-check workflows, document generation, review, and human approval.

Tessera may depend on both MovingSpace and CAL. Neither CAL nor MovingSpace should depend on Tessera.

## Dependency direction

The intended dependency graph is:

```text
External solver backend(s)
          ^
          | optional adapter / dispatch
      MovingSpace  -----> numerical result + reference evidence
          |                               |
          |                               v
          +----------------------------> CAL
                                          ^
                                          |
                                      Tessera
                           (orchestrates both; human review)
```

More precisely:

- MovingSpace may call an external solver through an optional adapter.
- Tessera may call MovingSpace and external solvers, then submit evidence to CAL.
- CAL receives serialized evidence and a declared contract; it does not call back into MovingSpace.
- MovingSpace core must remain usable without CAL.
- CAL core must remain usable without MovingSpace or Tessera.

## Evidence boundary

A solver result is data, not proof. A numerical benchmark should keep these roles distinct:

1. **Production calculation:** the selected solver computes the response.
2. **Independent reference:** a separately assembled calculation checks the result for the benchmark's stated scope.
3. **Contract evaluation:** CAL checks whether the submitted evidence satisfies the frozen verification contract.
4. **Engineering acceptance:** Tessera presents limitations and evidence for review by the responsible engineer.

The independent reference must not simply call the production solver through another wrapper. Independence is a property of the calculation path and assumptions, not the package name. For the first small truss benchmark, a direct-stiffness reference can be independently assembled and compared with the selected production backend.

A CAL PASS means only that the submitted evidence satisfied the specified contract. It does not mean that the structure is code-compliant, safe, or approved for construction unless the contract explicitly covers the relevant requirements and the engineering authority accepts that scope.

## First integration benchmark

Use a small, deterministic 3D truss as the first integration case.

- **Production calculation:** OpenSeesPy (optional backend).
- **Independent reference:** a small direct-stiffness assembly with its own element/global assembly path.
- **MovingSpace role:** benchmark definition, numerical normalization, comparison metrics, and reproducible driver; no dependency on CAL in the solver/reference calculation.
- **CAL role:** validate a versioned evidence record containing input identity, solver identity/version, units, boundary conditions, result quantities, reference quantities, tolerances, comparison outcomes, and provenance.
- **Tessera role:** orchestrate the run, retain artifacts, display discrepancies and limitations, and require human review.

The benchmark must include at least one passing case and negative cases such as altered boundary conditions, missing required result fields, unit mismatch, reference disagreement, and solver non-convergence. A missing or invalid evidence item must not be converted into PASS.

## Contract and schema ownership

Do not maintain independently edited copies of the same contract schema in all three repositories.

For the first integration, define the canonical evidence/contract schema in CAL because CAL evaluates that contract. MovingSpace should emit evidence conforming to a published schema version, without importing CAL's runtime package. Tessera should orchestrate against the same published schema version.

If the schema later becomes a genuinely shared domain-neutral standard, extract it into a separately versioned schema artifact/package. Do not create a shared package prematurely.

Every evidence record should identify at least:

- schema identifier and version;
- benchmark/case identifier and input digest;
- solver name, version, and configuration;
- units and sign conventions;
- boundary conditions and load case identity;
- production and reference outputs;
- comparison rule, tolerances, and outcome;
- provenance and artifact digests.

A schema-valid record is not necessarily numerically correct. Contract checks must distinguish structural validity, evidence completeness, and numerical comparison outcomes.

## Explicit non-goals

This decision does not:

- turn MovingSpace into a general-purpose FEM solver;
- move solver code into CAL;
- make CAL a numerical oracle;
- require every MovingSpace user to install CAL;
- require Tessera for research or command-line use;
- claim that one reference implementation proves correctness for all structural models;
- equate a CAL PASS with engineering approval or code compliance.

## Consequences

**Positive**
- Solver choice can change without rewriting CAL.
- MovingSpace remains focused on sensitivity research and mathematical verification.
- CAL can be tested independently of numerical solver behavior.
- Tessera can orchestrate multiple backends without owning their numerical kernels.
- Numerical drift and assurance-contract drift can be tested as separate failure classes.

**Costs and controls**
- The integration needs a stable, versioned evidence schema.
- Solver/reference independence must be reviewed and documented per benchmark.
- Adapter and backend versions must be captured in evidence.
- End-to-end tests must verify the full workflow without collapsing the separate test layers.

## Acceptance criteria for implementation

1. MovingSpace core imports and tests pass without CAL or OpenSeesPy installed.
2. CAL tests run without importing MovingSpace or a structural solver.
3. The truss production calculation and direct-stiffness reference have separate calculation paths.
4. A frozen evidence contract validates required fields and rejects malformed or incomplete evidence.
5. Numerical comparison outcomes are explicit and reproducible; contract validation does not silently recalculate structural response.
6. Tessera can orchestrate the workflow and present evidence, limitations, and human-review status.
7. Documentation distinguishes solver success, reference agreement, CAL contract verdict, and engineering acceptance.
