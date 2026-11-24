import math, os, sys, time
import numpy as np, pandas as pd
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import coo_matrix

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "Data")
EM = pd.read_csv(f"{D}/ise3230_emails_300_for_optimization.csv")
ST = pd.read_csv(f"{D}/ise3230_staff_5.csv")
LAB = pd.read_csv(f"{D}/ise3230_emails_300_eval_labels.csv").set_index("email_id")["label_for_evaluation_only"]
SLOT = 5

def default_deadline(r):
    return 120 if r >= 8 else (240 if r >= 5 else 360)

def build(staff=None, deadline_scale=1.0, time_scale=1.0, shift_ext=None, mult_override=None):
    em = EM.copy()
    em["arrival"] = pd.to_datetime(em["arrival_local"], utc=True).dt.tz_convert("America/New_York")
    em["deadline"] = em["arrival"] + pd.to_timedelta(em["risk_score"].apply(default_deadline) * deadline_scale, unit="m")
    st = ST.copy() if staff is None else ST[ST.staff_id.isin(staff)].copy()
    sh = st["working_hours"].str.split("-", expand=True)
    st["shift_start"] = pd.to_datetime("2008-08-06 " + sh[0]).dt.tz_localize("America/New_York")
    st["shift_end"] = pd.to_datetime("2008-08-06 " + sh[1]).dt.tz_localize("America/New_York")
    if shift_ext:
        for j, mins in shift_ext.items():
            st.loc[st.staff_id == j, "shift_end"] += pd.Timedelta(minutes=mins)
    if mult_override:
        for j, m in mult_override.items():
            st.loc[st.staff_id == j, "review_time_multiplier"] = m
    em = em.set_index("email_id"); st = st.set_index("staff_id")
    origin, horizon = st.shift_start.min(), st.shift_end.max()
    slots = pd.date_range(origin, horizon, freq="5min", inclusive="left")
    E, S = list(em.index), list(st.index)
    dur = {(i, j): math.ceil(em.at[i, "base_review_minutes"] * time_scale * st.at[j, "review_time_multiplier"] / SLOT) for i in E for j in S}
    cand = []
    for i in E:
        a, dl = em.at[i, "arrival"], em.at[i, "deadline"]
        for j in S:
            d = dur[i, j]
            for s in range(len(slots) - d + 1):
                st_, fin = slots[s], slots[s] + pd.Timedelta(minutes=d * SLOT)
                if st_ >= a and st_ >= st.at[j, "shift_start"] and fin <= dl and fin <= st.at[j, "shift_end"]:
                    cand.append((i, j, s))
    return dict(em=em, st=st, slots=slots, dur=dur, cand=cand, origin=origin)

def solve(m, secondary=True):
    em, st, dur, cand, origin = m["em"], m["st"], m["dur"], m["cand"], m["origin"]
    n = len(cand)
    rows, cols = [], []
    eidx = {i: k for k, i in enumerate(em.index)}
    occ = {}
    for c, (i, j, s) in enumerate(cand):
        rows.append(eidx[i]); cols.append(c)
        for t in range(s, s + dur[i, j]):
            occ.setdefault((j, t), []).append(c)
    r0 = len(eidx)
    for k, cs in enumerate(occ.values()):
        for c in cs:
            rows.append(r0 + k); cols.append(c)
    A = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(r0 + len(occ), n)).tocsr()
    risk = np.array([em.at[i, "risk_score"] for i, j, s in cand], float)
    arr_min = {i: (em.at[i, "arrival"] - origin).total_seconds() / 60 for i in em.index}
    delay = np.array([em.at[i, "risk_score"] * ((s + dur[i, j]) * SLOT - arr_min[i]) for i, j, s in cand])
    cons = [LinearConstraint(A, 0, 1)]
    t0 = time.time()
    r1 = milp(-risk, constraints=cons, integrality=np.ones(n), bounds=Bounds(0, 1))
    z1 = -r1.fun
    x = r1.x
    if secondary:
        cons2 = cons + [LinearConstraint(risk[None, :], z1 - 0.5, np.inf)]
        r2 = milp(delay, constraints=cons2, integrality=np.ones(n), bounds=Bounds(0, 1), options={"time_limit": 300})
        x = r2.x
    sel = [cand[c] for c in range(n) if x[c] > 0.5]
    return summarize(m, sel, n, A.shape[0], time.time() - t0)

def summarize(m, sel, nvar=None, ncon=None, rt=None):
    em, st, dur, slots = m["em"], m["st"], m["dur"], m["slots"]
    rr = sum(em.at[i, "risk_score"] for i, j, s in sel)
    wd = sum(em.at[i, "risk_score"] * ((slots[s] + pd.Timedelta(minutes=dur[i, j] * SLOT)) - em.at[i, "arrival"]).total_seconds() / 60 for i, j, s in sel)
    used = sum(dur[i, j] * SLOT for i, j, s in sel)
    avail = sum((st.shift_end - st.shift_start).dt.total_seconds() / 60)
    ids = [i for i, j, s in sel]
    hi = em[em.risk_score >= 8].index
    return dict(reviewed=len(sel), risk=int(rr), coverage=round(100 * rr / em.risk_score.sum(), 2),
                wdelay=round(wd / rr, 2) if rr else None, util=round(100 * used / avail, 2),
                hi_cov=round(100 * len(set(ids) & set(hi)) / len(hi), 1),
                phish_caught=int(LAB.loc[ids].sum()), phish_total=int(LAB.sum()),
                nvar=nvar, ncon=ncon, rt=round(rt, 2) if rt else None, sel=sel)

def greedy(m, order):
    dur, cand = m["dur"], m["cand"]
    by = {}
    for k in cand: by.setdefault(k[0], []).append(k)
    busy = {j: set() for j in m["st"].index}; out = []
    for i in order:
        f = [(s + dur[i, j], s, j) for _, j, s in by.get(i, []) if not any(t in busy[j] for t in range(s, s + dur[i, j]))]
        if f:
            _, s, j = min(f); out.append((i, j, s)); busy[j].update(range(s, s + dur[i, j]))
    return summarize(m, out)
