"""Qiming (启明) adapter for Terminal-Bench 2.1.

Qiming is a standalone EDA agent CLI (independent of Cline).  Preserves its
native tool loop.  Mirrors SWE-bench ``run_qiming_predict.py``:

    bun run /opt/qiming/packages/cli/src/index.ts -p <instruction> --cwd <cwd> --json

with env ``QIMING_HOME`` (per-trial transcript/meta) + ``OPENAI_BASE_URL`` /
``OPENAI_API_KEY`` (per-arm gw_proxy + dummy key).  A ``qiming.json`` config is
written into the workdir (apiBase/apiKey point at the gw_proxy).
"""

from __future__ import annotations

import json
import shlex
from typing import Annotated, Any, override

from pydantic import Field

from harbor.agents.capabilities import AgentCapabilities
from harbor.agents.options import Cli, InstalledAgentOptions
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from terminalbench.agents._base import TBBaseAgent, TB_AGENT_TIMEOUT

#: Qiming CLI invoked with the pre-mounted Bun runtime (overlay mounts
#: host /nas_train/app.e0031982/code/Qiming -> /opt/qiming:ro).
QIMING_BIN = "bun run /opt/qiming/packages/cli/src/index.ts"


class QimingOptions(InstalledAgentOptions):
    """Options for the Qiming Terminal-Bench adapter."""

    qiming_home: Annotated[str | None, Cli("--qiming-home")] = Field(
        default="/tmp/qiming_home",
        description="Qiming session home (transcript/meta) inside the container.",
    )
    timeout: Annotated[int | None, Cli("--timeout", fallback="QIMING_TB_TIMEOUT")] = Field(
        default=None,
        description="Qiming CLI timeout in seconds.",
    )
    lang: Annotated[str | None, Cli("--lang")] = Field(
        default="zh",
        description="Qiming system prompt language (zh default, en opt-in; verbatim-equivalent translation).",
    )


class QimingTB(TBBaseAgent):
    """Qiming harness adapter for Terminal-Bench 2.1."""

    capabilities: Any = AgentCapabilities()

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        opts = self._opts(QimingOptions, kwargs)
        self._qiming_home = opts.qiming_home or "/tmp/qiming_home"
        self._timeout = opts.timeout or TB_AGENT_TIMEOUT
        self._lang = opts.lang or "zh"

    @staticmethod
    @override
    def name() -> str:
        return "qiming"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        await self._install_bun(environment)

        check = await environment.exec(
            command=(
                "test -f /opt/qiming/packages/cli/src/index.ts "
                "&& echo yes || echo no"
            ),
        )
        if check.return_code != 0 or "yes" not in (check.stdout or ""):
            raise RuntimeError(
                "Qiming source not mounted at /opt/qiming; add overlay volume "
                "/nas_train/app.e0031982/code/Qiming:/opt/qiming:ro"
            )
        result = await environment.exec(command="bun --version")
        if result.return_code != 0:
            raise RuntimeError(f"Bun not available: {result.stderr}")

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        _task_cfg = getattr(environment, "task_env_config", None)
        cwd = str(getattr(_task_cfg, "workdir", None) or "/app")

        # Write qiming.json config into the workdir (mirrors run_qiming_predict.py).
        cfg = {
            "provider": "openai",
            "model": self._tb_model,
            "apiBase": self._tb_base_url,
            "apiKey": self._tb_api_key,
            "maxOutputTokens": 32000,
            "maxTurns": 400,
            "bashTimeoutMs": 600000,
            "toolOutputMaxChars": 60000,
            "statusLine": True,
            "contextWindow": 1000000,
        }
        cfg_json = json.dumps(cfg, indent=2)
        write_result = await environment.exec(
            command=(
                f"cat > {shlex.quote(cwd + '/qiming.json')} "
                f"<<'QCFG_EOF'\n{cfg_json}\nQCFG_EOF\n"
                f"test -s {shlex.quote(cwd + '/qiming.json')} && echo WROTE || echo FAIL"
            ),
        )
        if "WROTE" not in (write_result.stdout or ""):
            raise RuntimeError("failed to write qiming.json inside container")

        env = self._env_for_harness(extra={
            "QIMING_HOME": self._qiming_home,
        })

        cmd = (
            f"{QIMING_BIN} -p {shlex.quote(instruction)} "
            f"--cwd {shlex.quote(cwd)} --lang {self._lang} --json"
        )

        result = await environment.exec(
            command=cmd,
            env=env,
            timeout_sec=self._timeout,
        )

        context.metadata = {
            "stdout": result.stdout or "",
            "stderr": result.stderr or "",
            "exit_code": result.return_code,
            "qiming_home": self._qiming_home,
        }

        # Qiming may exit non-zero on recoverable gateway errors; grade output.
        if result.return_code != 0:
            context.metadata["exit_warning"] = (
                f"Qiming exited with code {result.return_code}; "
                f"verifier will grade output files. "
                f"stderr={(result.stderr or '')[:200]}"
            )
