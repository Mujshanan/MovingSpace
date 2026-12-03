import csv, math
from pathlib import Path
import openseespy.opensees as ops

FC, EC, FT = 39.75, 30275.0, 3.25
EPS_C0 = -2.0*FC/EC
FCU, EPS_U, LAMBDA = -0.20*FC, -0.006, 0.10
ES, B = 200000.0, 0.01
STEEL_FY = {"D8":518.0,"D10":526.0,"D12":529.0,"D20":579.0,"D25":579.0}
GF0_KPA_CM = {8:2.5,16:3.0,32:3.8}
D_MAX_LIST = [8,16,32]
LCH_LIST = [50.0,100.0,200.0,330.0]

def gf_for(dmax):
    return GF0_KPA_CM[dmax]*0.01*(FC/10.0)**0.7
def ets_for(gf,lch):
    return FT**2*lch/(2.0*gf)

out=Path("results_v02"); out.mkdir(exist_ok=True)
gf_rows, mat_rows, sec_rows, summary_rows = [],[],[],[]
all_energy_ok=True
for dmax in D_MAX_LIST:
    gf=gf_for(dmax)
    for lch in LCH_LIST:
        ets=ets_for(gf,lch); eps0=FT/EC; epsu=FT*(1/ets+1/EC)
        recovered=0.5*FT*lch*(epsu-eps0)
        rel=abs(recovered-gf)/gf
        ok=(gf>0 and ets>0 and math.isfinite(gf) and math.isfinite(ets) and rel<1e-10)
        all_energy_ok &= ok
        gf_rows.append({"dmax_scenario_mm":dmax,"Lch_mm":lch,"Gf_N_per_mm":gf,
                        "Ets_MPa":ets,"eps0":eps0,"epsu":epsu,
                        "Gf_recovered_N_per_mm":recovered,"relative_energy_error":rel,"passed":ok})
        ops.wipe()
        ops.uniaxialMaterial("Concrete02",1,-FC,EPS_C0,FCU,EPS_U,LAMBDA,FT,ets)
        ops.testUniaxialMaterial(1)
        for i in range(201):
            eps=epsu*i/200
            ops.setStrain(eps)
            stress,tangent=float(ops.getStress()),float(ops.getTangent())
            mat_rows.append({"dmax_scenario_mm":dmax,"Lch_mm":lch,"strain":eps,
                             "stress_MPa":stress,"tangent_MPa":tangent,"crack_opening_mm":eps*lch})
            if not (math.isfinite(stress) and math.isfinite(tangent)): all_energy_ok=False
        ops.wipe()

BSEC,HSEC,DEFF=305.0,552.0,472.5
YB=HSEC/2-DEFF
YT=HSEC/2-54.0
areas={d:math.pi*d*d/4 for d in [8,10,12,20,25]}
ZB=[-115,-69,-23,23,69,115]
ZT=[-90,0,90]

def run_section(dmax,lch):
    gf=gf_for(dmax); ets=ets_for(gf,lch)
    ops.wipe(); ops.model("basic","-ndm",2,"-ndf",3)
    ops.uniaxialMaterial("Concrete02",1,-FC,EPS_C0,FCU,EPS_U,LAMBDA,FT,ets)
    for tag,fy in [(2,579.0),(3,579.0),(4,529.0),(5,526.0)]:
        ops.uniaxialMaterial("Steel02",tag,fy,ES,B,15.0,0.925,0.15)
    ops.section("Fiber",1)
    ops.patch("rect",1,40,20,-HSEC/2,-BSEC/2,HSEC/2,BSEC/2)
    for z in ZB[:3]: ops.fiber(YB,z,areas[20],2)
    for z in ZB[3:]: ops.fiber(YB,z,areas[25],3)
    ops.fiber(YT,ZT[0],areas[12],4); ops.fiber(YT,ZT[2],areas[12],4)
    ops.fiber(YT,ZT[1],areas[10],5)
    ops.node(1,0,0); ops.node(2,0,0)
    ops.fix(1,1,1,1); ops.fix(2,0,1,0)
    ops.element("zeroLengthSection",1,1,2,1)
    ops.timeSeries("Linear",1); ops.pattern("Plain",1,1); ops.load(2,0,0,1)
    ops.constraints("Plain"); ops.numberer("Plain"); ops.system("BandGeneral")
    ops.test("NormUnbalance",1e-3,200); ops.algorithm("NewtonLineSearch")
    ops.integrator("DisplacementControl",2,3,2e-7); ops.analysis("Static")
    trace=[]; fail=None
    for step in range(1,501):
        rc=ops.analyze(1)
        if rc!=0: fail=step; break
        k=float(ops.nodeDisp(2,3)); m=float(ops.getLoadFactor(1))/1e6
        trace.append({"dmax_scenario_mm":dmax,"Lch_mm":lch,"step":step,"curvature_per_mm":k,"moment_kNm":m})
    ops.wipe()
    return trace,fail

for dmax in D_MAX_LIST:
    for lch in LCH_LIST:
        trace,fail=run_section(dmax,lch)
        sec_rows.extend(trace)
        ok=len(trace)>=100 and all(math.isfinite(x["moment_kNm"]) and math.isfinite(x["curvature_per_mm"]) for x in trace)
        summary_rows.append({"dmax_scenario_mm":dmax,"Lch_mm":lch,"converged_steps":len(trace),
                             "failed_at_step":fail,"peak_moment_kNm":max([x["moment_kNm"] for x in trace],default=float("nan")),
                             "last_moment_kNm":trace[-1]["moment_kNm"] if trace else float("nan"),
                             "last_curvature_per_mm":trace[-1]["curvature_per_mm"] if trace else float("nan"),
                             "passed_numerical_trace_gate":ok})
        print(("PASS" if ok else "FAIL")+f" | section dmax={dmax} Lch={lch:g}: {len(trace)} increments; fail_step={fail}")
        if not ok: print("  Section trace incomplete; do not interpret as a converged section envelope.")

def save(path,rows):
    if rows:
        keys=list(dict.fromkeys(k for r in rows for k in r))
        with (out/path).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
save("fracture_energy_sweep.csv",gf_rows)
save("concrete_tension_curves.csv",mat_rows)
save("section_moment_curvature.csv",sec_rows)
save("section_summary.csv",summary_rows)
section_ok=all(x["passed_numerical_trace_gate"] for x in summary_rows)
print("\nV0.2B SUMMARY")
print(f"Energy-consistency checks: {sum(x['passed'] for x in gf_rows)}/{len(gf_rows)}")
print(f"Concrete tension samples: {len(mat_rows)}")
print(f"Section scenarios with >=100 finite increments: {sum(x['passed_numerical_trace_gate'] for x in summary_rows)}/{len(summary_rows)}")
print("All numerical gates passed:",all_energy_ok and section_ok)
print("Limitations: aggregate-size scenarios are not measured; fcm is used as f'c proxy; Lch is a numerical scenario; top cover/bar positions are assumed; concrete is unconfined; no shear/bond-slip model.")
if not all_energy_ok or not section_ok: raise AssertionError("V0.2B numerical acceptance gate failed.")
