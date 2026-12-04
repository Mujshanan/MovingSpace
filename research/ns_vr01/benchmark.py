"""Run the closed-form NS-VR-01A certificate with rational intervals."""
from .validated import certificate, decimal_interval


def run_benchmark(terms: int = 60) -> dict:
    result = certificate(terms=terms)
    # Compare exact rational endpoints, not rounded decimal displays.
    if result["exact_error"].hi > result["error_bound"].lo:
        raise AssertionError("validated enclosure does not dominate exact error")
    return {
        "status": "ANALYTICAL_INTERVAL_CONTAINMENT_PASS",
        "arithmetic": "exact rational interval operations",
        "series_terms": terms,
        "quantities": {
            key: decimal_interval(result[key])
            for key in ("J_R", "I_R", "I_G", "E0", "growth",
                        "exact_error", "error_bound")
        },
        "scope": ("Manufactured smooth 2D field only; not arbitrary solver "
                  "outputs or model discrepancy."),
    }


if __name__ == "__main__":
    report = run_benchmark()
    print(report["status"])
    for name, (lo, hi) in report["quantities"].items():
        print(f"{name}: [{lo}, {hi}]")
    print(report["scope"])
