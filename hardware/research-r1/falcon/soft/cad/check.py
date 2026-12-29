"""Every check of this design on the drawing. Exits 1 if one fails.    python -B check.py"""
import here
import contextlib
import io
import runpy
import sys

lines, bad = [], []


def run(title, job):
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        job()
    got = [q for q in text.getvalue().splitlines() if q.strip()]
    print(f"=== {title}")
    print("\n".join(got))
    lines.extend(got)
    bad.extend(q for q in got if q.startswith("FAIL"))
    if not any(q.startswith("PASS") for q in got):
        bad.append(f"FAIL {title}: it checked nothing")


def balance():
    """The knock from which the collar is still pulled home, and what is left when the parts are not as light as drawn."""
    import parts, pods, study, strapkit
    asa, soft_ = {"tracker": 41.6 + 32.5 + 4.2, "battery": 27.8 + 32.7}, 11.2 + 19.9 + 1.2      # sliced grams: README.md
    load = {p: sum(r.grams for r in pods.table(p)) + sum(parts.SUNDRIES[p].values()) + asa[p] + soft_ for p in pods.PODS}
    nape, throat = 34.0 + 14, strapkit.throat_contents()["steel"].volume() * strapkit.STEEL + study.HOLDER
    print(f"     tracker pod {load['tracker']:.0f} g, battery pod {load['battery']:.0f}, nape {nape:.0f}, throat {throat:.0f}, collar {sum(load.values()) + nape + throat + study.STRAP:.0f}")
    for name, n in study.NECKS.items():
        m = [study.pods(n, tracker=load["tracker"] * k, battery=load["battery"] * k, nape=nape * k) for k in (1, 1.05)]
        a, b = study.firm(n, m[0], throat), study.firm(n, m[1], throat * .95)
        print(f"{'PASS' if min(a, b) >= 40 else 'FAIL'} {name} neck: swings home after a knock of 40 degrees or more  {a:.0f}; {b:.0f} with 5% more above and 5% less at the throat")


def cap():
    import assembly, nosecap, pods, soft
    c, sh = nosecap.cap(), pods.SHELLS["tracker"]
    hit = {k: round((c ^ s).volume(), 2) for k, s in sh.items() if k != "gasket" and (c ^ s).volume() > .05}
    print(f"{'FAIL' if hit else 'PASS'} the nose's cap touches only air  {hit or ''}")
    b = soft.bridge()[0]
    gap = assembly.place(soft.F.n, c, soft.POD_AT, soft.RIDE + soft.STRAP_T, 0).translate((0, -assembly.LINE_Y, 0)).min_gap(b, 20)
    print(f"{'PASS' if gap >= .5 else 'FAIL'} the cap clears the bridge by 0.5 or more  {gap:.2f} mm")


if __name__ == "__main__":
    import pods
    run("pods", pods.check)
    run("bridge, shoes and strap", lambda: runpy.run_path(str(here.CAD / "check_fit.py")))
    run("wire", lambda: runpy.run_path(str(here.CAD / "check_wire.py")))
    run("cap", cap)
    run("balance", balance)
    print(f"\n{sum(q.startswith('PASS') for q in lines)} passed, {len(bad)} failed")
    print("\n".join(bad))
    sys.exit(bool(bad))
