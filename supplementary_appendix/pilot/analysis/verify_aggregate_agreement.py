"""Verify the deposited primary pilot agreement estimates from aggregate counts."""
from pathlib import Path
import csv, math
from collections import Counter
BASE = Path(__file__).resolve().parent / "aggregate_results"
C = ("D1", "D2", "D3", "D4", "D5", "S1", "S2")
K = ("Y", "N", "U", "NA")
def read(name):
    with (BASE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-12)
def main():
    data = read("pair_disagreement.csv")
    expected = {r["criterion"]: r for r in read("agreement.csv")}
    assert len(data) == 70 and set(expected) == set(C)
    for c in C:
        rows = [r for r in data if r["criterion"] == c]
        assert len(rows) == 10 and {r["pair"] for r in rows} == {f"{i:02}" for i in range(1,11)}
        counts = [[int(r[k]) for k in K] for r in rows]
        assert all(sum(x) == 4 and min(x) >= 0 for x in counts)
        if c not in ("D3", "D4"): assert all(x[3] == 0 for x in counts)
        totals = [sum(x[i] for x in counts) for i in range(len(K))]
        n = sum(totals)
        po = sum(sum(v*(v-1) for v in x)/12 for x in counts)/10
        pe = sum((v/n)**2 for v in totals)
        kappa = (po-pe)/(1-pe)
        # Equal complete panel: nominal alpha uses expected disagreement without replacement.
        de = (n*n-sum(v*v for v in totals))/(n*(n-1))
        alpha = 1-(1-po)/de
        e = expected[c]
        assert all(int(e[k]) == v for k,v in zip(K, totals))
        assert int(e["rated"]) == n == 40 and int(e["complete_pairs"]) == 10
        assert close(po,float(e["observed_complete"]))
        assert close(kappa,float(e["fleiss_kappa"]))
        assert close(alpha,float(e["krippendorff_alpha"]))
        print(f"{c}: observed={po:.4f}, kappa={kappa:.6f}, alpha={alpha:.6f}")
    print("PASS: all seven primary agreement estimates reproduce from aggregate counts")
if __name__ == "__main__":
    main()
