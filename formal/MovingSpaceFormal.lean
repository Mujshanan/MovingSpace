import MovingSpaceFormal.GHRS
import MovingSpaceFormal.GHRS.CappedSlack
import MovingSpaceFormal.GHRS.MultiStage
import MovingSpaceFormal.Paper0.T57BExactIncrementalClosure
import MovingSpaceFormal.Paper0.T57BOutsideLocality

import ASTT_CRT_GHRS_SCALE.UnifiedASTTTheorem
import ASTT_CRT_GHRS_SCALE.CertifiedReuseStep
import ASTT.Core.CertifiedStep
import ASTT.Instances.CFST
import ASTT.Instances.WoodburyCertificate
import ASTT.Instances.WoodburyMatrix
import ASTT.Instances.WoodburyNeumann
import ASTT.Instances.WoodburyScalarNeumann
import ASTT.Instances.WoodburyOperatorOutput
import ASTT.Instances.WoodburyOutput

namespace MovingSpaceFormal

theorem add_zero_example (n : Nat) : n + 0 = n := by
  rfl

end MovingSpaceFormal
