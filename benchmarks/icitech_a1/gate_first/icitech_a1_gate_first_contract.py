"""ICITECH A1 Gate-First contract harness (pre-FEM integration).

This is a synthetic model-admissibility and execution-order test.
It does NOT run OpenSeesPy, predict beam response, or validate material laws.
"""
from dataclasses import dataclass, replace
from typing import Optional

EPS = 1.0e-9

@dataclass(frozen=True)
class BeamModel:
    # ICITECH A1 nominal geometry (mm); placeholders are explicit.
    width: float = 305.0
    overall_depth: float = 552.0
    effective_depth: float = 472.5
    total_length: float = 5060.0
    support_left: float = 700.0
    support_right: float = 4360.0
    point_load_x: float = 2530.0
    # A simple connected member chain used only for topology checks.
    nodes: tuple = (0, 1, 2, 3, 4)
    elements: tuple = ((0,1), (1,2), (2,3), (3,4))
    # Material inputs: fcm proxy and measured tensile strength.
    fc_proxy: float = 39.75
    Ec: float = 30275.0
    ft: float = 3.25
    steel_E: float = 200000.0
    # Explicit analysis constraints.
    has_left_pin: bool = True
    has_right_roller: bool = True
    load_is_defined: bool = True
    # Valid material-region jump is allowed; it is not a geometry failure.
    region_Ec: tuple = (30275.0, 28000.0)

@dataclass
class Audit:
    gate_id: str
    reason: str
    details: dict

class Counters:
    def __init__(self):
        self.K = self.f = self.solve = self.sens = 0

def validate(model: BeamModel) -> Optional[Audit]:
    # G-SECTION: positive section dimensions and effective depth in section.
    if model.width <= EPS or model.overall_depth <= EPS:
        return Audit("G-SECTION", "non-positive section dimension",
                     {"width": model.width, "depth": model.overall_depth})
    if not (0.0 < model.effective_depth < model.overall_depth):
        return Audit("G-SECTION", "effective depth outside section",
                     {"d": model.effective_depth, "h": model.overall_depth})

    # G-SUPPORT: supports ordered and contained in the member.
    if not (0.0 <= model.support_left < model.support_right <= model.total_length):
        return Audit("G-SUPPORT", "support coordinates invalid",
                     {"left": model.support_left, "right": model.support_right,
                      "length": model.total_length})
    if not (model.support_left < model.point_load_x < model.support_right):
        return Audit("G-LOAD", "point load outside support span",
                     {"load_x": model.point_load_x})

    # G-CONNECT: all elements reference known nodes and form one connected chain.
    node_set = set(model.nodes)
    if len(node_set) != len(model.nodes) or not model.elements:
        return Audit("G-CONNECT", "duplicate nodes or empty element set", {})
    adjacency = {n:set() for n in node_set}
    for a,b in model.elements:
        if a not in node_set or b not in node_set or a == b:
            return Audit("G-CONNECT", "element references invalid node",
                         {"element": (a,b)})
        adjacency[a].add(b); adjacency[b].add(a)
    reached = set()
    stack = [model.nodes[0]]
    while stack:
        n = stack.pop()
        if n not in reached:
            reached.add(n); stack.extend(adjacency[n] - reached)
    if reached != node_set:
        return Audit("G-CONNECT", "disconnected structural topology",
                     {"unreached_nodes": sorted(node_set - reached)})

    # G-MATERIAL: admissible positive material parameters.
    if min(model.fc_proxy, model.Ec, model.ft, model.steel_E) <= 0:
        return Audit("G-MATERIAL", "non-positive material parameter",
                     {"fc_proxy": model.fc_proxy, "Ec": model.Ec,
                      "ft": model.ft, "steel_E": model.steel_E})
    if any(E <= 0 for E in model.region_Ec):
        return Audit("G-MATERIAL", "invalid regional modulus", 
                     {"region_Ec": model.region_Ec})

    # G-BC: explicit support and loading definitions.
    if not (model.has_left_pin and model.has_right_roller and model.load_is_defined):
        return Audit("G-BC", "required support or load definition missing",
                     {"left_pin": model.has_left_pin,
                      "right_roller": model.has_right_roller,
                      "load_defined": model.load_is_defined})
    return None

def execute_pipeline(model: BeamModel, counters: Counters):
    audit = validate(model)
    if audit is not None:
        # Contract: absolutely no downstream function is called.
        return "REJECTED", audit
    counters.K += 1
    counters.f += 1
    counters.solve += 1
    counters.sens += 1
    return "ACCEPTED", None

def assert_case(name, model, expected_gate):
    c = Counters()
    status, audit = execute_pipeline(model, c)
    if expected_gate is None:
        assert status == "ACCEPTED" and audit is None, (name, status, audit)
        assert (c.K,c.f,c.solve,c.sens) == (1,1,1,1), (name,c.__dict__)
        return {"test":name,"status":status,"gate":"PASS","K":c.K,"f":c.f,
                "solve":c.solve,"sens":c.sens}
    assert status == "REJECTED" and audit is not None, (name,status,audit)
    assert audit.gate_id == expected_gate, (name,audit.gate_id,expected_gate)
    assert (c.K,c.f,c.solve,c.sens) == (0,0,0,0), (name,c.__dict__)
    return {"test":name,"status":status,"gate":audit.gate_id,"reason":audit.reason,
            "K":c.K,"f":c.f,"solve":c.solve,"sens":c.sens}

base = BeamModel()
cases = [
    ("TC-BEAM-01-SECTION-COLLAPSE", replace(base, width=0.0), "G-SECTION"),
    ("TC-BEAM-02-SUPPORT-ORDER", replace(base, support_right=650.0), "G-SUPPORT"),
    ("TC-BEAM-03-DISCONNECTED-MESH", replace(base, elements=((0,1),(1,2),(3,4))), "G-CONNECT"),
    ("TC-BEAM-04-INVALID-MATERIAL", replace(base, Ec=-1.0), "G-MATERIAL"),
    ("TC-BEAM-05-MISSING-BC", replace(base, has_right_roller=False), "G-BC"),
    # Positive control: valid reference configuration.
    ("TC-BEAM-PASS-01-REFERENCE", base, None),
    # Positive control: legitimate regional stiffness change is not a geometry rejection.
    ("TC-BEAM-PASS-02-REGIONAL-MATERIAL-JUMP",
     replace(base, region_Ec=(30275.0, 24000.0)), None),
]
results = [assert_case(*case) for case in cases]

# Ensure each negative fixture violates only its intended primary predicate.
assert len([r for r in results if r["status"] == "REJECTED"]) == 5
assert len([r for r in results if r["status"] == "ACCEPTED"]) == 2
assert all((r["K"],r["f"],r["solve"],r["sens"]) == (0,0,0,0)
           for r in results if r["status"] == "REJECTED")

print("ICITECH A1 Gate-First synthetic contract tests: PASS")
print("negative cases:", sum(r["status"]=="REJECTED" for r in results))
print("positive controls:", sum(r["status"]=="ACCEPTED" for r in results))
print("rejected downstream invocations:",
      sum(r["K"]+r["f"]+r["solve"]+r["sens"] for r in results
          if r["status"]=="REJECTED"))
for row in results:
    print(row)
