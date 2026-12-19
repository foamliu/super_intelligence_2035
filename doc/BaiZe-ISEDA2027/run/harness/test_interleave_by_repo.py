#!/usr/bin/env python3
"""Self-test for run_verified_full.interleave_by_repo (2026-12-03).

Why this exists: predict workdirs are per-repo and `_worker` holds the repo lock for the
whole agent run, so with repo-clustered SWE-bench ids any `--workers N>1` degenerates to
~1x.  `interleave_by_repo` spreads pending ids round-robin across repos.  This test pins
the invariants:

  1. id set + per-repo order preserved
  2. no two adjacent ids share a repo UNLESS every other repo is already drained
  3. the first N scheduled ids cover N distinct repos (the actual concurrency win)
  4. degenerate inputs (empty / single id / single repo) are unchanged

Run: python3 test_interleave_by_repo.py
"""
import importlib.util
from pathlib import Path

SRC = Path(__file__).resolve().parent / "swebench_verified_full" / "run_verified_full.py"
spec = importlib.util.spec_from_file_location("rvf", SRC)
rvf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rvf)

# synthetic SWE-bench-Verified-like distribution (repo-clustered order, 500 ids)
COUNTS = {"django/django": 114, "sympy/sympy": 75, "scikit-learn/scikit-learn": 43,
          "matplotlib/matplotlib": 23, "astropy/astropy": 22, "pytest-dev/pytest": 19,
          "sphinx-doc/sphinx": 16, "pylint-dev/pylint": 9, "psf/requests": 8,
          "pydata/xarray": 7, "mwaskom/seaborn": 6, "pallets/flask": 4}
PAD = 500 - sum(COUNTS.values())   # filler repo so the pool is 500 ids


def build():
    ids, insts = [], {}
    for repo, n in COUNTS.items():
        owner, name = repo.split("/")
        for i in range(n):
            iid = f"{owner}__{name}-{1000 + i}"
            ids.append(iid)
            insts[iid] = {"instance_id": iid, "repo": repo}
    for i in range(PAD):
        iid = f"extra__pad-{i}"
        ids.append(iid)
        insts[iid] = {"instance_id": iid, "repo": "extra/pad"}
    return ids, insts


def main():
    ids, insts = build()
    out = rvf.interleave_by_repo(list(ids), insts)

    assert len(out) == len(ids), (len(out), len(ids))
    assert set(out) == set(ids), "id set changed"

    for repo in insts[ids[0]]["repo"], "django/django", "pallets/flask":
        assert [i for i in ids if insts[i]["repo"] == repo] == \
               [i for i in out if insts[i]["repo"] == repo], f"order within {repo} changed"

    rem = dict(COUNTS)
    rem["extra/pad"] = PAD
    prev = None
    for iid in out:
        repo = insts[iid]["repo"]
        if prev is not None and repo == prev:
            others = sum(v for k, v in rem.items() if k != prev)
            assert others == 0, f"adjacent same-repo {repo} while {others} left elsewhere"
        rem[repo] -= 1
        prev = repo

    for w in (2, 3, 5, 8):
        assert len({insts[i]["repo"] for i in out[:w]}) == w, f"workers={w} would collide"

    assert rvf.interleave_by_repo([], insts) == []
    one = "django__django-1000"
    assert rvf.interleave_by_repo([one], insts) == [one]
    only = [i for i in ids if insts[i]["repo"] == "django/django"]
    assert rvf.interleave_by_repo(only, insts) == only

    before = sum(1 for x, y in zip(ids, ids[1:]) if insts[x]["repo"] == insts[y]["repo"])
    after = sum(1 for x, y in zip(out, out[1:]) if insts[x]["repo"] == insts[y]["repo"])
    print("ALL GREEN")
    print(f"  ids={len(ids)} repos={len({v['repo'] for v in insts.values()})}")
    print(f"  adjacent same-repo pairs: before={before} after={after}")
    print(f"  head-8 repos: {[insts[i]['repo'].split('/')[-1] for i in out[:8]]}")


if __name__ == "__main__":
    main()
