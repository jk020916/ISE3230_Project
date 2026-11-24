"""Post-optimality scenarios for Section 5 of the report.

Run from anywhere:  python post_optimality/exps.py
Writes results.csv / results.json next to this file (takes ~2 minutes).
"""
import json, os
from concurrent.futures import ProcessPoolExecutor
from model import build, solve, greedy

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = ["reviewed", "risk", "coverage", "wdelay", "hi_cov", "phish_caught", "nvar", "rt"]


def run(spec):
    name, kw, secondary = spec
    r = solve(build(**kw), secondary=secondary)
    r.pop("sel")
    return name, {k: (float(v) if hasattr(v, "item") else v) for k, v in r.items()}


if __name__ == "__main__":
    # wdelay is only meaningful for scenarios solved with the secondary objective (True below)
    specs = [("base", {}, True)]
    specs += [(f"drop_{j}", {"staff": [x for x in "ABCDE" if x != j]}, False) for j in "ABCDE"]
    specs += [(f"ext60_{j}", {"shift_ext": {j: 60}}, False) for j in "ABCDE"]
    specs += [(f"dl_{s}", {"deadline_scale": s}, True) for s in (0.5, 0.75, 1.25, 1.5)]
    specs += [(f"rt_{s}", {"time_scale": s}, True) for s in (0.8, 1.2)]
    specs += [("train_juniors", {"mult_override": {"A": 1.0, "D": 1.0}}, False)]

    with ProcessPoolExecutor(6) as ex:
        out = dict(ex.map(run, specs))

    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    with open(os.path.join(HERE, "results.csv"), "w") as f:
        f.write("scenario," + ",".join(KEYS) + "\n")
        for k, v in out.items():
            f.write(k + "," + ",".join(str(v[c]) for c in KEYS) + "\n")

    m = build()
    em = m["em"]
    for name, order in [("FIFO", sorted(em.index, key=lambda i: (em.at[i, "arrival"], i))),
                        ("Risk-based", sorted(em.index, key=lambda i: (-em.at[i, "risk_score"], em.at[i, "arrival"], i)))]:
        g = greedy(m, order); g.pop("sel"); print(name, g)
    for k, v in out.items():
        print(k, v)
