#!/usr/bin/env python3
"""L2.live e2e self-verify for DelayCornerIdent-001 on .75 hfhds201."""
import os, sys, tempfile, zipfile, traceback

REPO = "/nasdata/app.e0031982/code/EDA-Flow-Bench"
sys.path.insert(0, os.path.join(REPO, "scripts"))
from eda_flow_judge import EDASession

CASE = "EDA-Eval-DesignFlow-DelayCornerIdent-001"
REF_DIR = os.path.join(REPO, "benchmarks", "EDA-Eval-DesignFlow", "reference", CASE)
REF_SCRIPT = os.path.join(REF_DIR, "reference_solution", "delay_corner_checker.py")
LIVE_NEG = os.path.join(REF_DIR, "negative", "live_neg_fixture_only.py")

sys.path.insert(0, REF_DIR)
import check as chk


def make_zip(src_py):
    tmp = tempfile.mkdtemp(prefix="delay_selftest_")
    sub = os.path.join(tmp, "submit.zip")
    with zipfile.ZipFile(sub, "w") as z:
        z.write(src_py, "delay_corner_checker.py")
    return sub


def main():
    results = []
    ref_zip = make_zip(REF_SCRIPT)
    try:
        ok, errs, stage = chk.check_static(ref_zip, REF_DIR)
        results.append(("REF check_static", ok, errs, stage))
    except Exception as e:
        results.append(("REF check_static", False, "EXC %s" % e, "exception"))

    print("Opening .75 session...")
    try:
        sess = EDASession(task_id="delaycorner_live_selftest", eval_id="delaycorner_selftest", timeout=300)
        sess.__enter__()
        print("  session workdir:", sess.workdir)
    except Exception as e:
        print("  FAILED to open session:", e)
        traceback.print_exc()
        ok5, errs5, stage5 = chk.check_live(ref_zip, REF_DIR, None)
        results.append(("check_live(sess=None) env_skip", ok5, errs5, stage5))
        _print(results)
        return

    try:
        try:
            ok, errs, stage = chk.check_live(ref_zip, REF_DIR, sess)
            results.append(("REF check_live", ok, errs, stage))
        except Exception as e:
            results.append(("REF check_live", False, "EXC %s" % e, "exception"))

        neg_zip = make_zip(LIVE_NEG)
        try:
            ok, errs, stage = chk.check_static(neg_zip, REF_DIR)
            results.append(("live_neg check_static (tooth-indep)", ok, errs, stage))
        except Exception as e:
            results.append(("live_neg check_static", False, "EXC %s" % e, "exception"))

        try:
            ok, errs, stage = chk.check_live(neg_zip, REF_DIR, sess)
            results.append(("live_neg check_live (expect FAIL n)", ok, errs, stage))
        except Exception as e:
            results.append(("live_neg check_live", False, "EXC %s" % e, "exception"))
    finally:
        try:
            sess.__exit__(None, None, None)
        except Exception:
            pass

    try:
        ok, errs, stage = chk.check_live(ref_zip, REF_DIR, None)
        results.append(("check_live(sess=None) env_skip", ok, errs, stage))
    except Exception as e:
        results.append(("check_live(sess=None)", False, "EXC %s" % e, "exception"))

    _print(results)


def _print(results):
    print("")
    print("=" * 70)
    print("DELAY CORNER IDENT L2.live SELF-VERIFY RESULTS")
    print("=" * 70)
    all_ok = True
    for name, ok, errs, stage in results:
        if "expect FAIL" in name:
            tag = "PASS(expected FAIL)" if not ok else "FAIL(UNEXPECTED PASS!)"
            if ok:
                all_ok = False
        elif "env_skip" in name:
            if ok and "env_skip" in (errs or ""):
                tag = "PASS(env_skip)"
            else:
                tag = "FAIL"
                all_ok = False
        elif ok:
            tag = "PASS"
        else:
            tag = "FAIL"
            all_ok = False
        print("  [%s] %s" % (tag, name))
        if errs:
            print("       errs: %s" % errs[:400])
        if stage:
            print("       stage: %s" % stage)
    print("=" * 70)
    print("OVERALL:", "ALL GREEN" if all_ok else "HAS FAILURES")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
