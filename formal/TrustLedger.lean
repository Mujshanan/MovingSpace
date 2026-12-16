import Lean

open Lean Elab Command Meta

namespace TrustLedger

/-- Verdict on one theorem from the trust ledger. -/
inductive Verdict where
  | pure
  | declaredAxioms
  | compilerInTrust
  | openGap
  deriving Repr, DecidableEq

def verdictOf (axioms : Array Name) : Verdict :=
  if axioms.contains ``sorryAx then .openGap
  else if axioms.contains ``Lean.ofReduceBool then .compilerInTrust
  else if axioms.isEmpty then .pure
  else .declaredAxioms

/-- Version-one statement fingerprint. Fix pretty-printing options when comparing runs. -/
def statementHash (type : Expr) : MetaM UInt64 := do
  let rendered ← ppExpr type
  return hash rendered.pretty

structure Record where
  name : Name
  stmtHash : UInt64
  edges : Array Name
  axioms : Array Name
  verdict : Verdict
  deriving Repr

/-- Build a record using direct expression edges and Lean's transitive axiom collector. -/
def buildRecord (n : Name) : MetaM Record := do
  let env ← getEnv
  let some info := env.find? n
    | throwError "unknown constant: {n}"
  let typeEdges := info.type.getUsedConstants
  let valueEdges := match info.value? with
    | some value => value.getUsedConstants
    | none => #[]
  let edges := (typeEdges ++ valueEdges).foldl (init := #[]) fun acc edge =>
    if edge == n || acc.contains edge then acc else acc.push edge
  let axioms ← collectAxioms n
  return {
    name := n
    stmtHash := ← statementHash info.type
    edges := edges
    axioms := axioms
    verdict := verdictOf axioms
  }

/-- Parse the expected verdict used by the acceptance test command. -/
def parseVerdict (n : Name) : Except String Verdict :=
  if n == `pure then .ok .pure
  else if n == `declaredAxioms then .ok .declaredAxioms
  else if n == `compilerInTrust then .ok .compilerInTrust
  else if n == `openGap then .ok .openGap
  else .error s!"unknown verdict name: {n}"

end TrustLedger

open TrustLedger in
elab "#trustLedger " n:ident : command => do
  let record ← liftTermElabM <| buildRecord n.getId
  logInfo m!"name: {record.name}\nstatement hash: {record.stmtHash}\nedges ({record.edges.size}): {record.edges}\naxioms: {record.axioms}\nverdict: {repr record.verdict}"

open TrustLedger in
elab "#trustLedgerCheck " n:ident " => " expected:ident : command => do
  let expectedVerdict ←
    match parseVerdict expected.getId with
    | .ok verdict => pure verdict
    | .error message => throwError message
  let record ← liftTermElabM <| buildRecord n.getId
  unless record.verdict == expectedVerdict do
    throwError m!"TrustLedger acceptance failure for {n.getId}: expected {repr expectedVerdict}, got {repr record.verdict}; axioms={record.axioms}"
  logInfo m!"TrustLedger acceptance passed: {n.getId} => {repr record.verdict}"
