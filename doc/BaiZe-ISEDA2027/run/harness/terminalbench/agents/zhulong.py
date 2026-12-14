"""Zhulong (Cline EDA fork, no policy) adapter for Terminal-Bench 2.1.

Zhulong = the ``eda_platform`` Cline fork.  Preserves the native Cline tool
loop but runs the EDA-domain fork binary.  This is the CONTROL arm (no policy
engine).

Mirrors SWE-bench ``run_single.py:run_zhulong``:

    bun run /opt/eda_platform/apps/cli/src/index.ts -c <cwd> --data-dir <dir> \\
        -P openai-compatible -m <model> -k dummy --auto-approve true \\
        --compaction basic --thinking <level> --json <instruction>
"""

from __future__ import annotations

import shlex
from typing import Annotated, Any, override

from pydantic import Field

from harbor.agents.capabilities import AgentCapabilities
from harbor.agents.options import Cli, InstalledAgentOptions
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from terminalbench.agents._base import TBBaseAgent, TB_AGENT_TIMEOUT

#: Zhulong CLI invoked with the pre-mounted Bun runtime (overlay mounts
#: host ~/.bun/bin/bun -> /opt/bun/bun and eda_platform -> /opt/eda_platform:ro).
ZHULONG_BIN = "bun run /opt/eda_platform/apps/cli/src/index.ts"


class ZhulongOptions(InstalledAgentOptions):
    """Options for the Zhulong (no-policy) Terminal-Bench adapter."""

    data_dir: Annotated[str | None, Cli("--data-dir")] = Field(
        default="/tmp/zhulong_tb_data",
        description="Independent Zhulong data directory.",
    )
    thinking: Annotated[str | None, Cli("--thinking", fallback="ZHULONG_THINKING")] = Field(
        default="low",
        description="Zhulong thinking effort (none|low|medium|high|xhigh).",
    )
    timeout: Annotated[int | None, Cli("--timeout", fallback="ZHULONG_TB_TIMEOUT")] = Field(
        default=None,
        description="Zhulong CLI timeout in seconds.",
    )


class Zhulong(TBBaseAgent):
    """Zhulong harness adapter for Terminal-Bench 2.1 (no policy)."""

    capabilities: Any = AgentCapabilities()

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        opts = self._opts(ZhulongOptions, kwargs)
        self._data_dir = opts.data_dir or "/tmp/zhulong_tb_data"
        self._thinking = opts.thinking or "low"
        self._timeout = opts.timeout or TB_AGENT_TIMEOUT

    @staticmethod
    @override
    def name() -> str:
        return "zhulong"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        await self._install_bun(environment)

        check = await environment.exec(
            command=(
                "test -f /opt/eda_platform/apps/cli/src/index.ts "
                "&& echo yes || echo no"
            ),
        )
        if check.return_code != 0 or "yes" not in (check.stdout or ""):
            raise RuntimeError(
                "eda_platform source not mounted at /opt/eda_platform; "
                "add overlay volume "
                "/nas_train/app.e0031982/harness/eda_platform:/opt/eda_platform:ro"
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
        cwd = str(getattr(_task_cfg, "workdir", None) or "/root")

        # Configure the openai-compatible provider with baseUrl via `auth`.
        # Mirrors run_single.py:run_zhulong, which seeds providers.json with the
        # per-arm gw_proxy URL and dummy key (gw_proxy injects the real key).
        auth_cmd = (
            f"{ZHULONG_BIN} auth "
            f"-p openai-compatible "
            f"-k {shlex.quote(self._tb_api_key)} "
            f"-m {shlex.quote(self._tb_model)} "
            f"-b {shlex.quote(self._tb_base_url)} "
            f"--data-dir {shlex.quote(self._data_dir)}"
        )
        env = self._env_for_harness()
        auth_result = await environment.exec(command=auth_cmd, env=env)
        if auth_result.return_code != 0:
            raise RuntimeError(
                f"Zhulong auth failed (exit {auth_result.return_code}): "
                f"{(auth_result.stderr or '')[:500]}"
            )

        cmd = (
            f"{ZHULONG_BIN} -c {shlex.quote(cwd)} "
            f"--data-dir {shlex.quote(self._data_dir)} "
            f"-P openai-compatible -m {shlex.quote(self._tb_model)} "
            f"--auto-approve true --compaction basic "
            f"--thinking {shlex.quote(self._thinking)} "
            f"--json {shlex.quote(instruction)}"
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
        }

        # Non-zero exit with a run_result event → verifier grades output files.
        if result.return_code != 0:
            stdout = result.stdout or ""
            has_run_result = '"run_result"' in stdout
            if not has_run_result:
                raise RuntimeError(
                    f"Zhulong exited with code {result.return_code} "
                    f"with no run_result event: "
                    f"{(result.stderr or '')[:500]}"
                )
            context.metadata["exit_warning"] = (
                f"Zhulong exited with code {result.return_code} but produced "
                f"a run_result; verifier will grade output files. "
                f"stderr={(result.stderr or '')[:200]}"
            )
