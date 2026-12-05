import unittest
from benchmarks.ghrs_multistage import (
    Disposition, GateReport, KernelState, WorkflowState,
)
from benchmarks.ghrs_workflow_adapter import (
    CertificateEvidence, CheckResult, GHRSWorkflowAdapter,
)

class GHRSWorkflowAdapterTests(unittest.TestCase):
    def setUp(self):
        self.adapter = GHRSWorkflowAdapter()
        self.current = WorkflowState("mesh-A", "linear", 0)
        self.proposed = WorkflowState("mesh-B", "linear", 1)
        self.state = KernelState(self.current)
        self.gates = GateReport(True, True, True, True, True, True, True)
        self.good = CertificateEvidence(
            error=0.02, cert_bound=0.03, rho=0.2, residual=0.024,
            enclosure_radius=0.0, budget_used=2, budget_cap=5, tolerance=0.05
        )

    def test_valid_certificate_and_gates_accept(self):
        out = self.adapter.evaluate(self.state, self.proposed, self.gates,
                                    self.good, mandatory_failure=False, step_index=1)
        self.assertEqual(out.certificate_result, CheckResult.CORRECT)
        self.assertEqual(out.transition.disposition, Disposition.ACCEPTED)
        self.assertEqual(out.transition.state.current, self.proposed)

    def test_invalid_certificate_rejects_recoverably(self):
        bad = CertificateEvidence(
            error=0.2, cert_bound=0.03, rho=0.2, residual=0.024,
            enclosure_radius=0.0, budget_used=2, budget_cap=5, tolerance=0.05
        )
        out = self.adapter.evaluate(self.state, self.proposed, self.gates,
                                    bad, mandatory_failure=False, step_index=2)
        self.assertEqual(out.certificate_result, CheckResult.REJECT)
        self.assertEqual(out.transition.disposition, Disposition.REJECTED)
        self.assertEqual(out.transition.state, self.state)

    def test_budget_exhaustion_abstains(self):
        over = CertificateEvidence(
            error=0.02, cert_bound=0.03, rho=0.2, residual=0.024,
            enclosure_radius=0.0, budget_used=6, budget_cap=5, tolerance=0.05
        )
        out = self.adapter.evaluate(self.state, self.proposed, self.gates,
                                    over, mandatory_failure=False, step_index=3)
        self.assertEqual(out.certificate_result, CheckResult.ABSTAIN)
        self.assertEqual(out.transition.disposition, Disposition.ABSTAINED)
        self.assertEqual(out.transition.state.first_failure_index, 3)

    def test_gate_failure_rejects_even_with_valid_certificate(self):
        gates = GateReport(True, True, False, True, True, True, True)
        out = self.adapter.evaluate(self.state, self.proposed, gates,
                                    self.good, mandatory_failure=False, step_index=4)
        self.assertEqual(out.transition.disposition, Disposition.REJECTED)

    def test_abstention_is_absorbing(self):
        stopped = KernelState(None, True, 1, frozenset({"evidence"}))
        out = self.adapter.evaluate(stopped, self.proposed, self.gates,
                                    self.good, mandatory_failure=False, step_index=2)
        self.assertEqual(out.certificate_result, CheckResult.ABSTAIN)
        self.assertEqual(out.transition.disposition, Disposition.ABSTAINED)
        self.assertEqual(out.transition.state, stopped)

if __name__ == "__main__":
    unittest.main(verbosity=2)
