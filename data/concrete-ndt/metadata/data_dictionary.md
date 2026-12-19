# Data dictionary and modelling cautions

## Known measurement domains

| Domain | Source naming | Meaning | Initial treatment |
|---|---|---|---|
| Specimen geometry | `core`, `cube` | Drilled core or fabricated cube | Keep as a population/domain indicator |
| Rebound hammer | `rn_R`, `rn_Q` | R- and Q-type rebound numbers | Preserve method, lab, position and replicate |
| Ultrasonic testing | `us` | Ultrasonic velocity and time of flight | Preserve lab, path/position, TOF and UPV |
| Destructive test | `compressive_strength` | Measured compressive strength and test descriptors | Candidate target; preserve test standard and specimen dimensions |

## Required normalized keys

Before joining, inspect the original column headers and designation key. The normalized schema should retain at least:

- `specimen_id`
- `specimen_type` (core/cube)
- `laboratory_id`
- `method` (R, Q, UPV/TOF, destructive)
- `measurement_position` or path identifier, where present
- `replicate_id`, where present
- `value`
- `unit`
- `source_file`
- `source_row`

Do not create a join from row order. Use the specimen designation and the source's designation-key files.

## Validation before modelling

1. Confirm unit conventions and decimal separators from the raw headers and metadata.
2. Check specimen-level uniqueness of destructive strength records.
3. Quantify repeated NDT observations per specimen, method and laboratory.
4. Check missingness and laboratory coverage by specimen type.
5. Detect impossible or inconsistent values without silently deleting them.
6. Compare the joined specimen IDs against each source file's coverage.
7. Keep all transformations in scripts and preserve a raw-to-processed audit trail.

## Leakage-resistant evaluation

- Keep all observations from a specimen in one partition.
- Prefer grouped cross-validation by specimen.
- Add leave-one-laboratory-out evaluation where coverage permits.
- Report core-only and cube-only performance separately before considering pooled models.
- Avoid treating repeated readings as independent specimens.
- Report sample counts at both measurement-row and unique-specimen levels.
