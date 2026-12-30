"""DeepSWE pier agent adapters (qiming / cline / pi).

Each adapter subclasses ``pier.agents.installed.base.BaseInstalledAgent`` and is
loaded via ``pier run --agent-import-path deepswe_agents.<mod>:<Class>``.

Run from the repo so the package is importable, e.g.::

    PYTHONPATH=run/harness pier run -p ~/deep-swe/tasks \
        --agent-import-path deepswe_agents.qiming:QimingAgent \
        --model openai/deepseek-v4-pro-cloud \
        --ae OPENAI_BASE_URL=http://<HOST_IP>:<PORT>/v1 \
        --ae OPENAI_API_KEY=dummy \
        --mounts-json '[...]' -o <jobs_dir> -n 1 -k 1 --yes

Token / API-call accounting is recorded by the gw_proxy usage sidecar JSONL
(``GW_USAGE_LOG``), not from the harness stdout — the harnesses do not reliably
report token counts.  Each adapter still archives its stdout to
``/logs/agent/<name>.stdout.txt`` for trace back-tracking.
"""

from __future__ import annotations

__all__ = ["QimingAgent", "ClineAgent", "PiAgent"]
