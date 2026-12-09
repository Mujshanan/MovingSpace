# MovingSpace — Detailed Research and Development Roadmap

**Document status:** Research development plan  
**Revision date:** 2026-12-09  
**Repository:** [Mujshanan/MovingSpace](https://github.com/Mujshanan/MovingSpace)  
**Default branch:** `main`  
**Research focus:** Moving-space directional sensitivity, PEDAT sensitivity-error analysis and verification

---

## 1. Purpose

This document consolidates MovingSpace's research identity, mathematical scope, theory stack, software architecture, verification obligations, benchmark programme, formalization strategy and staged development sequence.

It distinguishes established mathematical statements from implemented software, numerical experiments, formal proofs and certified estimators. Those are different evidence levels and must never be conflated.

## 2. Research identity

MovingSpace is a solver-independent Python research library for investigating directional sensitivity reliability in parameter-dependent Galerkin spaces, especially when geometry, operators, supports/lifts and mechanical trial spaces evolve together.

The central question is:

> When a parameter changes the physical problem and the approximation space, how accurately can the directional derivative of the computed solution or quantity of interest be estimated, and under what assumptions can its error be bounded or certified?

MovingSpace is not:
- a general-purpose FEM solver;
- a structural optimization or project workflow platform;
- a replacement for Tessera;
- a claim that accurate state solutions imply accurate sensitivities;
- a collection point for unrelated manuscripts, datasets or research branches.

Tessera owns engineering project workflows, structural solvers, code checks and optimization. MovingSpace owns the mathematical sensitivity framework and its independent verification.

## 3. Current repository baseline

The `main` branch contains the installable `src/movingspace/` package, initial finite-dimensional moving-Galerkin directional derivative oracle, moving-subspace kinematics tests, PEDAT-V04A theory documentation, architecture, research scope, verification specification and repository governance.

### Evidence status

| Workstream | Current status |
|---|---|
| Python package scaffold/import | Implemented on `main` |
| Finite-dimensional moving-Galerkin directional derivative oracle | Initial test reference |
| Moving-subspace kinematics | Initial tests |
| PEDAT-V04A closure-based sensitivity-error theorem | Analytically documented under stated assumptions |
| PEDAT-V04A formal Lean proof | Not verified |
| Moving-domain scalar diffusion specialization | Analytically derived; numerical benchmark pending |
| A posteriori sensitivity estimator | Not implemented/validated |
| Certified sensitivity-error bound software | Not implemented |
| Directional ray-fidelity certificate | Research target; not yet validated |
| Dimension-changing trial-space transfer framework | Research design; not yet implemented |
| FEM adapters | Deferred |
| Structural mechanics benchmarks | Deferred until reduced mathematical benchmarks pass |

Python package CI and scoped linting cover `src/movingspace` and `tests`. Legacy ICITECH A1 benchmark lint debt remains separately tracked in issue #51; scoped CI must not be described as proof that every legacy script is lint-clean.

## 4. Mathematical problem and notation

Let \(\theta\) be a parameter vector and \(d\) a declared direction. A parameterized variational problem has:
- a physical geometry map \(\Phi_\theta\);
- a pulled-back operator or bilinear form \(\widehat a_\theta\);
- a load functional \(\widehat\ell_\theta\);
- support constraints and affine lifting \(g_\theta\);
- a parameter-dependent homogeneous trial subspace \(V_h(\theta)\).

A useful abstract representation is
\[
u_\theta \in g_\theta+V(\theta),\qquad
a_\theta(u_\theta,v)=\ell_\theta(v)
\]
for admissible test functions, with the total state and homogeneous correction kept distinct.

The directional derivative is \(D_d u\), evaluated along \(\theta+s d\). Every benchmark must state the normalization of \(d\), the admissible perturbation interval, and whether the derivative is material/reference or Eulerian/physical.

### Non-negotiable distinctions

1. Geometry mapping \(\Phi_\theta\) is not the same object as trial-space evolution \(\Psi_\theta\).
2. A basis is not the subspace it spans; basis/gauge motion must not be mistaken for physical subspace motion.
3. Support/lifting derivatives are separate from homogeneous trial-space derivatives.
4. State error and sensitivity error are different quantities.
5. A finite-difference indicator is not a certified derivative.
6. An estimator is not a bound unless every constant and residual contribution is reliably bounded.
7. A theorem is not a formal proof; a formal proof is not a validated numerical implementation.

## 5. Core theory programme

### 5.1 Moving-space kinematics

Represent a differentiable family of trial subspaces through its projector and basis-independent normal velocity. The derivative of an arbitrary basis is gauge-dependent; the physically relevant motion is the normal component of the subspace variation.

The finite-dimensional kinematics oracle currently checks:
- analytic projector derivative against central finite differences;
- differentiated projector identities;
- invariance under nonsingular basis transformations;
- zero normal velocity under pure basis-gauge motion;
- normal component of the derivative of projection error.

The current oracle uses Euclidean orthogonal projection. It must not be described as the mechanical energy-orthogonal projector.

### 5.2 Moving-Galerkin directional derivative identity

The finite-dimensional directional oracle includes parameter-dependent operator, load, affine lift and trial basis. It compares differentiated discrete equations with central finite differences and tests that omitting lift or trial-space motion terms is detected.

Next theory tasks:
- retain a clean algebraic identity independent of any FEM backend;
- distinguish total-state and homogeneous-correction conventions;
- make the normal subspace-motion term basis/gauge invariant;
- compare the moving-space derivative with an orthogonal fixed-space proxy;
- quantify the defect introduced by subspace motion.

### 5.3 PEDAT-V04A closure-based sensitivity-error theorem

The theorem is documented analytically under explicit assumptions.

Let \((V,b_0)\) be a real Hilbert space, \(\widehat V_h\subset V\) a possibly nonclosed linear subspace, and \(W=\overline{\widehat V_h}\) its closure in the \(b_0\)-norm. Let \(\bar\Pi:V\to W\) be the orthogonal projection. Define the error
\[
e(t)=\widehat y_h(t)-\widehat y(t).
\]

Assumptions:
- **A1:** the pulled-back bounded bilinear forms \(\widehat b_t\) are operator-norm differentiable at zero, with \(\widehat b_0=b_0\).
- **A2:** \(\widehat y(t)\) and \(\widehat y_h(t)\) are strongly differentiable in \(V\).
- **A3:** a localized derivative-form bound exists:
  \[
  |b'_0(u,v_h)|\le \beta\,|u|_{\Omega_V}\,\|v_h\|_{b_0},
  \]
  with the continuity needed to extend the estimate to \(W\).
- **A4-c:** exact pullback of the moving Galerkin space gives a fixed reference subspace and Galerkin orthogonality for nearby \(t\).

Differentiated orthogonality and closure extension yield
\[
b_0(\dot e,w)=-b'_0(e,w),\qquad w\in W.
\]
Writing \(\bar\Pi\dot e\) for the projection component, one obtains
\[
\|\bar\Pi\dot e\|_{b_0}\le \beta\,\delta_{0,V},
\qquad
\delta_{0,V}=|e|_{\Omega_V}.
\]
The orthogonal complement is controlled by the continuous solution derivative:
\[
\|(I-\bar\Pi)\dot e\|_{b_0}
=
\|(I-\bar\Pi)\dot{\widehat y}\|_{b_0}
=\bar\delta_1.
\]
Pythagoras gives
\[
\boxed{
\|\dot e\|_{b_0}
\le
\sqrt{(\beta\,\delta_{0,V})^2+\bar\delta_1^2}.
}
\]

The closure extension is important because \(\widehat V_h\) need not be closed. Difference quotients of \(\widehat y_h(t)\) lie in \(\widehat V_h\), and strong differentiability plus closedness of \(W\) places the derivative in \(W\).

The theorem is not yet formally Lean-verified. Its constants are not automatically computable certified values. A case-specific \(\beta\) must be established from the operator derivative and localization assumptions.

### 5.4 Moving-domain scalar diffusion specialization

For an orientation-preserving map \(T_t:\widehat\Omega\to\Omega(t)\), with \(F_t=DT_t\), \(J_t=\det F_t>0\), and scalar diffusivity \(\kappa\), the pulled-back coefficient is
\[
C_t=\kappa(T_t,t)\,J_t\,F_t^{-1}F_t^{-T}.
\]
Both inverse-derivative terms are required when differentiating \(C_t\). The implementation must check orientation preservation, regularity, coercivity and the declared material/reference convention.

For a localized energy seminorm, a candidate derivative-form constant is
\[
\beta=
\operatorname*{ess\,sup}_{\widehat\Omega_V}
\left\|C_0^{-1/2}C'_0C_0^{-1/2}\right\|_2,
\]
provided the derivative coefficient is supported in the declared localization region and \(C_0\) is uniformly SPD. The support condition is essential; it must not be inferred from a convenient subregion.

The documented manufactured example currently requires the full domain as the active region. Its high-order quadrature and finite-difference benchmark remains pending. No numerical result or certified bound is claimed.

## 6. Target software architecture

### Layer 1 — parameter and geometry

- parameter vectors and directions;
- reference-to-physical geometry maps;
- Jacobian, determinant and directional map derivatives;
- admissibility checks such as (J>0);
- explicit reference/material versus Eulerian conventions.

### Layer 2 — variational problem

- bilinear/operator representation;
- load and load derivative;
- boundary conditions and affine lifting;
- coercivity and continuity metadata;
- state and sensitivity solution contracts.

### Layer 3 — approximation spaces

- fixed or parameter-dependent trial subspaces;
- basis representation and gauge transformations;
- projectors and normal subspace velocity;
- exact pullback versus approximate transfer;
- dimension-changing space maps and bounded transfer operators.

### Layer 4 — sensitivity analysis

- state solve and differentiated state equation;
- operator, load, support/lift and space-motion terms;
- direct/adjoint and finite-difference reference methods;
- quantity-of-interest sensitivity.

### Layer 5 — estimation and certification

- primal and dual residuals;
- localized operator-derivative weighting;
- projection and orthogonal-complement contributions;
- a posteriori bounds with explicit assumptions;
- directional ray-fidelity and interval certificates.

### Layer 6 — verification

- algebraic manufactured cases;
- independent finite-difference sweeps;
- basis/gauge invariance;
- conditioning and admissibility tests;
- mesh/trial-space refinement;
- formal proof and numerical benchmark evidence.

No public API should be frozen until its mathematical contract and nontrivial tests exist.

## 7. Development sequence

### Stage A — stabilize mathematical reference oracles

1. Preserve the moving-Galerkin derivative oracle.
2. Preserve the independent moving-subspace projector oracle.
3. Add support/lift motion tests with nonzero baseline error.
4. Add orthogonal fixed-space proxy tests.
5. Add a nontrivial case where normal subspace velocity is nonzero.
6. Add a basis transformation sweep and condition-number stress cases.

**Exit gate:** each identity has an independent algebraic reference and negative tests that detect omitted terms.

### Stage B — PEDAT-V04A proof and theorem audit

1. Freeze theorem notation and assumptions A1–A4-c.
2. Audit closure extension and differentiability arguments.
3. Separate theorem statements from PDE specialization.
4. Translate the proof into Lean using a pinned Mathlib/toolchain version.
5. Compile from a clean environment with no `sorry`, admitted axioms or placeholder proof.
6. Record exact toolchain, dependencies, commit and build command.

**Exit gate:** proof compiles reproducibly and the source corresponds exactly to the documented theorem. Until then status remains “analytically audited, not formally verified.”

### Stage C — 1D moving-domain diffusion benchmark

Use the clamped/reference 1D domain (widehatOmega=(0,1)) and the manufactured mapping/coefficient already documented.

Tasks:
- implement map (T_t), Jacobian and pulled-back coefficient (C_t);
- verify (J_t>0) over the complete tested parameter interval;
- implement the exact analytic (C'_0);
- compare analytic derivatives with central finite differences over a logarithmic step sweep;
- use sufficiently high-order quadrature and report quadrature convergence;
- implement a small P1 reference FE solve;
- compare the analytical sensitivity, differentiated discrete sensitivity and finite-difference diagnostics;
- record full error tables, not a selected favourable step.

**Exit gate:** reproducible benchmark, independently checked pullback derivative, quadrature study and finite-difference convergence region. This benchmark is numerical verification, not by itself a certified estimator.

### Stage D — implement PEDAT error decomposition

Implement separate quantities for:
- primal baseline error (e(0));
- localized primal error contribution (delta_{0,V});
- derivative-form bound (\beta);
- orthogonal-complement contribution (\bar\delta_1);
- resulting sensitivity-error upper bound.

Every quantity must carry provenance, units/norm convention, domain of validity and whether it is exact, estimated or certified.

**Exit gate:** the implementation refuses to label a value certified unless all required assumptions and upper bounds are supplied and checked.

### Stage E — residual estimators and certification

Develop reliable global energy estimators first. Investigate localized estimates only with a proof of local reliability or a conservative global-to-local bound. Include:
- primal residual;
- dual residual for QoI estimates;
- algebraic solver error;
- quadrature error;
- geometry and coefficient representation error;
- data and boundary-condition error;
- floating-point allowance.

Sampling plus a safety factor is not a proof of a bound. A fine-grid difference is an indicator unless a guaranteed tail/error bound is established.

**Exit gate:** independently known sensitivity errors are enclosed by the claimed certified bound across a nontrivial benchmark family, with all constants and effectivity values reported.

### Stage F — dimension-changing moving spaces

The eventual framework should not require a single fixed discrete space (W_0) when the number or identity of basis functions changes.

Research direction:
- define admissible transfer operators between endpoint spaces;
- bound transfer/projection stability;
- distinguish physical space evolution from arbitrary basis gauge;
- formulate finite-step sensitivity certificates for (W_h(t));
- account explicitly for transfer error and endpoint residuals;
- investigate endpoint cancellation in (E_J(t)-E_J(0));
- use interval bounds rather than unverified common-space saturation assumptions.

No claim of a general theorem should be made until the transfer assumptions and error terms are explicit.

### Stage G — quantity-of-interest and adjoint extension

- define QoI functionals and their parameter dependence;
- implement primal and adjoint problems;
- derive moving-space contributions to QoI sensitivity;
- investigate dual-weighted residual localization;
- keep state sensitivity error and QoI sensitivity error distinct;
- test against manufactured QoIs with nonzero adjoint error.

### Stage H — structural mechanics adapter

Only after Stages A–E are verified:
- define a solver-independent variational data contract;
- implement a reduced 1D bar or truss benchmark;
- compare a fixed-geometry sensitivity with a moving-geometry case;
- test support motion and design-variable perturbations;
- use Tessera only as an external consumer or workflow orchestrator through a versioned interface.

Do not introduce a full building FEM dependency to validate the first theorem.

## 8. Verification levels and acceptance

| Level | Meaning | Minimum evidence |
|---|---|---|
| V0 | Software integrity | install/import, deterministic tests, pinned dependencies |
| V1 | Algebraic identity | independently evaluated finite-dimensional identities |
| V2 | Derivative verification | analytic derivative vs central-difference sweep |
| V3 | Invariance and robustness | gauge invariance, admissibility, conditioning and perturbation tests |
| V4 | Estimator verification | observed errors, estimator, effectivity and proof-backed bounds |
| V5 | Refinement | nested/non-nested space studies and convergence reporting |
| F1 | Formal theorem verification | clean Lean build, pinned toolchain, no unfinished proofs |

A passing V0–V3 test suite does not imply V4 certification. A formal proof of an abstract theorem does not prove that a particular numerical implementation satisfies its assumptions.

## 9. Benchmark programme

### Benchmark 1 — finite-dimensional moving Galerkin

Purpose: exact differentiated discrete equations with operator, load, lift and trial-basis motion.

Acceptance:
- central-difference step sweep;
- detects omitted lift and basis-motion terms;
- basis/gauge invariance;
- declared conditioning and direction normalization.

### Benchmark 2 — moving-subspace kinematics

Purpose: verify projector derivative and normal velocity independently.

Acceptance:
- rotating subspace case;
- pure gauge-motion control;
- projector constraints;
- independent finite-difference comparison.

### Benchmark 3 — 1D moving-domain diffusion

Purpose: verify pullback and coefficient derivative, then exercise PEDAT assumptions.

Acceptance:
- (J>0);
- both inverse derivative terms present;
- coefficient derivative agrees with finite differences;
- quadrature and solve tolerance studies;
- full-domain localization for the current manufactured example.

### Benchmark 4 — PEDAT error bound

Purpose: compare actual sensitivity error with theorem components and, later, certified upper bounds.

Acceptance:
- report each bound component separately;
- include cases with nonzero primal and orthogonal-complement errors;
- no heuristic indicator labelled certified.

### Benchmark 5 — moving structural reduced model

Purpose: connect the verified mathematics to a small mechanics problem without turning MovingSpace into a solver.

Acceptance:
- independent reference solution;
- geometry/support/space contributions separated;
- no full-building or code-compliance claim.

## 10. Data, dependencies and reproducibility

- Keep the core package lightweight and solver-independent.
- Python 3.11+ is the current package baseline; pin exact versions for formal proof and benchmark reproduction.
- Record Mathlib/Lean versions separately from Python package versions.
- Store benchmark definitions and small reproducible inputs in the repository.
- Keep large/private datasets in a controlled external archive with checksums, source, licence and transformation history.
- Do not commit restricted data or unlicensed third-party material.
- Use fixed random seeds where stochastic test data are used.
- Record quadrature order, solver tolerances, finite-difference step sequence and hardware/software environment.

## 11. Relationship with Tessera and CAL

### Tessera

Tessera is the structural engineering workflow and production repository. MovingSpace may later provide a mathematically stable sensitivity component to Tessera, but only through a versioned API and an explicit dependency. Tessera should not import research internals or treat an unvalidated estimator as an engineering approval.

### CAL

CAL is a separate execution-governance/evidence component. It is not the mathematical theorem, not a solver and not a substitute for numerical verification. Keep CAL separately versioned and outside `src/movingspace/`. Its licence decision remains pending; do not redistribute it until resolved.

## 12. Research stream boundaries

Keep the core package focused on PEDAT, ALE/moving-Galerkin sensitivity and directly relevant benchmarks.

Adjacent topics—including dual-cage FFD/geometry-mechanics, concrete NDT/material calibration, retrofit decision research, topology-repair experiments and unrelated manuscript streams—remain isolated unless a specific reusable mathematical or software dependency is demonstrated. Preserve provenance and history when moving any material. Avoid broad repository consolidation that mixes unrelated research questions.

## 13. Git and review policy

- Use focused branches for theory, implementation, formalization and benchmarks.
- One PR should address one mathematical or software obligation.
- PRs must state assumptions, non-goals, test commands, numerical evidence and proof status.
- Keep the default branch installable and testable.
- Do not merge because a branch is old or because the open-PR count is high.
- Do not force-push, delete branches or merge without explicit approval.
- Record theorem revision and benchmark version together when one depends on the other.

## 14. Immediate priority queue

1. Keep the current package and algebraic oracles stable.
2. Complete support/lift and orthogonal fixed-space proxy tests.
3. Audit and freeze PEDAT-V04A assumptions and closure proof.
4. Compile the Lean proof in a pinned environment; until then do not call it formally verified.
5. Implement and run the 1D moving-domain diffusion benchmark.
6. Add full finite-difference and quadrature sweeps.
7. Implement PEDAT bound components with exact/estimated/certified labels.
8. Only then begin residual estimator certification.
9. Investigate dimension-changing transfer operators after the fixed-reference theorem and benchmark are stable.
10. Add QoI/adjoint weighting and a reduced structural mechanics adapter later.

## 15. Definition of done

A research milestone is complete only when:
- mathematical statement and assumptions are explicit;
- derivation is independently audited;
- implementation has a narrow documented contract;
- an independent benchmark exists;
- tests include nontrivial and negative cases;
- numerical tolerances and conditioning are reported;
- theorem, formal proof, software and certification statuses are stated separately;
- reproducibility metadata are committed;
- limitations and unsupported cases are explicit.

## Appendix A — Core references in this repository

- [Repository map and governance](REPOSITORY_MAP.md)
- [Research scope](RESEARCH_SCOPE.md)
- [Architecture](ARCHITECTURE.md)
- [Verification specification](VERIFICATION_SPECIFICATION.md)
- [PEDAT-V04A closure theorem](PEDAT_V04A_CLOSURE_THEOREM.md)
- [MovingSpace repository](https://github.com/Mujshanan/MovingSpace)
- [Tessera repository](https://github.com/Mujshanan/Tessera)
