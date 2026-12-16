import TrustLedger

open TrustLedger

namespace TrustLedgerAcceptance

theorem pureThm : 1 + 1 = 2 := rfl

/-- Deliberate test fixture: this theorem must be classified as an open gap. -/
theorem gapThm : False := by
  sorry

theorem compilerThm : (List.range 100).length = 100 := by
  native_decide

#trustLedger pureThm
#trustLedger gapThm
#trustLedger compilerThm

#trustLedgerCheck pureThm => pure
#trustLedgerCheck gapThm => openGap
#trustLedgerCheck compilerThm => compilerInTrust

end TrustLedgerAcceptance
