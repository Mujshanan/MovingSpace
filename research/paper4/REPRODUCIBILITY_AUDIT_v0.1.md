# Paper 4 — Reproducibility Audit v0.1

**Working title:** *Topology-Guided Classification with Certified Global Repair for Structural Design*  
**Repository branch:** `research/paper4-topology-repair-audit`  
**Status:** source-code audit; no engineering validation or certification established.

## 1. Purpose

This audit checks whether the numerical repair claims in the supplied draft follow from the supplied Python implementation. The script `audit_paper4_repair.py` preserves the stated objective functions, constraints, bounds, and fatigue fallback rule. It does not tune the model to reproduce the reported target values.

## 2. Reproduced outputs

With the supplied six-entry high-rise vector, 20-entry tapered-column vector, and ten-member fatigue vector, SLSQP converges to the following approximate results (tight optimizer tolerances are specified in the script):

| Case | Supplied draft claim | Output of supplied model | Audit |
|---|---:|---:|---|
| High-rise | 1.14 → 0.89 | 1.6667 → 1.3334 | Not reproduced |
| Column, +0% | Failure | 1.6667 → 1.3344 | Above 1.0 |
| Column, +10% | Not stated | 1.6667 → 1.2121 | Above 1.0 |
| Column, +20% | 1.12 | 1.6667 → 1.1114 | Approximate value reproduced, but still above 1.0 |
| Frame fatigue, redistribution | 1.16 → 1.01 | 1.1664 → 0.2519 | Contradicts claimed redistribution failure |
| Frame fatigue, local strengthening | 1.16 → 0.34 | Fallback is not executed | Not reproduced |

Small last-digit differences may occur across SciPy/BLAS versions. The script prints optimizer success and the resulting vectors so the run can be inspected.

## 3. Why the supplied examples do not yet establish topology-guided repair

### 3.1 High-rise

The drift proxy is
`1 / (0.6 min(s) + 0.4 mean(s))`.
The equality constraint fixes the mean. The optimizer can improve the proxy by redistributing the allocation toward a more uniform vector. This is a useful toy illustration of redistribution under a fixed-sum constraint, but the reported 1.14 → 0.89 values do not follow from the supplied input.

### 3.2 Single column

The column routine uses the same drift proxy as the high-rise routine, with only an upper bound on mean allocation. It does not encode a series-system load path, member force equilibrium, stability, buckling, or a column-specific resistance model. Its +20% result is about 1.111, which remains above the apparent threshold of 1.0. The code therefore does not yet show a successful column repair.

### 3.3 Frame fatigue

The fatigue objective is the maximum of ten independent Miner-damage values, while the constraint fixes the sum of the ten stresses. Under these assumptions, minimizing the maximum damage equalizes the stresses. The maximum damage then falls below 1.0, so the conditional local-strengthening branch is skipped. This model cannot support the claim that redistribution fails but local strengthening succeeds.

The local-strengthening line `S2[idx] *= 0.7` also changes stress directly without modelling a section-property change, stiffness redistribution, equilibrium re-analysis, or a member resistance update. It is not yet a physically meaningful strengthening operator.

## 4. Claims not reproducible from the supplied material

The classification figures (RBF 80.9%, FFT 94.0% ± 1.6%, Wasserstein 93.2% ± 2.6%, and leakage-inflated RBF 98.4%) cannot be independently reproduced because the draft does not provide the synthetic-curve generator, dataset, labels, train/test split, preprocessing, feature construction, random seeds, repetition protocol, or confidence-interval definition.

The leakage claim involving `tot` also needs a feature-provenance audit: specify exactly how `tot` is computed and when it becomes available relative to the prediction time.

## 5. Required redesign before claiming topology dependence

Do not alter parameters merely to force the target table. Define each physical toy problem first, then derive its feasible set and repair operator.

- **Redundant high-rise analogue:** define parallel load paths, equilibrium, member capacities, and a fixed total material budget. Redistribution should change the load/capacity margin while preserving the budget.
- **Series-column analogue:** define serial components or a column resistance/stability model in which the weakest segment governs. State whether material is added locally or globally and enforce the corresponding budget.
- **Local fatigue analogue:** define member-level stress histories and fatigue damage, plus a compatibility/equilibrium model that constrains admissible redistribution. Strengthening must change a physical parameter (e.g. section modulus or fatigue resistance), followed by re-analysis. Do not directly scale stress as a proxy for added section.

Each example must have a common baseline definition, a stated feasibility threshold, explicit design variables, physical constraints, and a repair success condition. A topology claim requires showing that the admissible intervention sets differ because of the modelled connectivity/load-path structure—not merely because three different constraints were coded.

## 6. Certification boundary

SLSQP success is not a global-optimality certificate. It only reports convergence according to the numerical solver's termination criteria. A future certified-repair layer must separately state and verify:

1. the mathematical model and its assumptions;
2. feasibility of the returned design;
3. the required objective or safety bound;
4. whether the result is local, globally optimal, or merely feasible;
5. the provenance and validity of all numerical inputs.

Lean can formalize a precise repair contract and proof obligations once these are fixed. It cannot certify an underspecified physical model simply by formalizing the optimizer's output.

## 7. Current disposition

- Preserve the classification and repair figures as **provisional/unverified**.
- Treat the present script as a falsification/reproducibility audit, not as corrected evidence for the paper.
- Do not use “certified global repair” as an established result yet.
- Next experiment: specify the three topology models mathematically, then implement them with shared reporting and independent feasibility checks.
