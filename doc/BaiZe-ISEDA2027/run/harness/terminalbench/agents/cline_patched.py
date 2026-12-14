"""Cline-patched adapter for Terminal-Bench 2.0.

Preserves the native Cline CLI tool loop (read_file / write_to_file /
execute_command / multi-turn fix).  Uses an independent ``--data-dir`` so
the patched Cline's globalState.json does not collide with the loop's own
Cline instance (same design as SWE-bench run_harness.py:run_cline_patched).

Install: npm install -g @anthropic-ai/cline (or use pre-built tarball)
Run:     cline -c <cwd> --data-dir /tmp/cline_tb_data \
             -P openai -m kimi-k2.6-cloud -k <key> \
             --auto-approve true --json <instruction>
"""

from __future__ import annotations

import shlex
from typing import Annotated, Any, override

from pydantic import Field

from harbor.agents.capabilities import AgentCapabilities
from harbor.agents.options import Cli, InstalledAgentOptions
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from terminalbench.agents._base import TBBaseAgent, TB_AGENT_TIMEOUT, TB_MODEL


class ClinePatchedOptions(InstalledAgentOptions):
    """Options for the Cline-patched Terminal-Bench adapter."""

    cline_version: Annotated[
        str | None,
        Cli("--cline-version", fallback="CLINE_TB_VERSION"),
    ] = Field(
        default=None,
        description="npm version of @anthropic-ai/cline to install.",
    )
    data_dir: Annotated[
        str | None,
        Cli("--data-dir"),
    ] = Field(
        default="/tmp/cline_tb_data",
        description="Independent Cline data directory (avoids collision with host Cline).",
    )
    timeout: Annotated[
        int | None,
        Cli("--timeout", fallback="CLINE_TB_TIMEOUT"),
    ] = Field(
        default=None,
        description="Cline CLI timeout in seconds.",
    )
    thinking: Annotated[
        str | None,
        Cli("--thinking", fallback="CLINE_THINKING"),
    ] = Field(
        default="low",
        description="Cline thinking effort (none|low|medium|high|xhigh).",
    )


class ClinePatched(TBBaseAgent):
    """Cline-patched harness adapter for Terminal-Bench 2.0.

    Native tool loop preserved: Cline reads files, writes files, executes
    commands, and iterates on fixes — all via its built-in tool-use cycle.
    """

    capabilities: ClassVar = AgentCapabilities()  # no special capabilities

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        opts = self._opts(ClinePatchedOptions, kwargs)
        self._cline_version = opts.cline_version or "latest"
        self._data_dir = opts.data_dir or "/tmp/cline_tb_data"
        self._timeout = opts.timeout or TB_AGENT_TIMEOUT
        self._thinking = opts.thinking or "low"

    @staticmethod
    @override
    def name() -> str:
        return "cline-patched"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        """Install Cline CLI inside the Docker container.

        Priority 1 — use a pre-mounted Cline at ``/opt/cline-modules`` (read-only
        volume from the host's ``~/.bun/install/global/node_modules``, injected
        by the Docker overlay).  The platform-specific ELF binary at
        ``@cline/cli-linux-x64/bin/cline`` has Bun embedded and only needs
        glibc, so no Node.js or npm install is required.  This avoids the
        6+ minute npm dependency-tree download inside the container.

        Priority 2 — fall back to ``npm install -g cline`` (slow, ~6 min).
        Uses a LOCAL cache (``/tmp/npm-cache-cline``) to avoid cross-device
        hardlink (EXDEV) failures on NFS-mounted ``/root/.npm/_cacache``.
        """
        await self._install_node(environment)

        # Fast path: overlay already mounted cline at /opt/cline-modules.
        check = await environment.exec(
            command=(
                "test -f /opt/cline-modules/@cline/cli-linux-x64/bin/cline "
                "&& echo yes || echo no"
            ),
        )
        if check.return_code == 0 and "yes" in (check.stdout or ""):
            await self.exec_as_root(
                environment,
                command=(
                    "ln -sf /opt/cline-modules/@cline/cli-linux-x64/bin/cline "
                    "/usr/local/bin/cline && "
                    "cline --version"
                ),
            )
            result = await environment.exec(command="cline --version")
            if result.return_code != 0:
                raise RuntimeError(
                    f"Cline pre-mount check failed: {result.stderr}"
                )
            self._version = result.stdout.strip()
            return

        # Fallback: npm install (slow, ~6 min).
        # npm package is unscoped "cline" (NOT "@anthropic-ai/cline" which
        # does not exist on npm).  Cline Bot Inc. publishes as "cline".
        ver = self._cline_version
        await self.exec_as_root(
            environment,
            command=(
                f"echo '--- npm config ---' && "
                f"npm config get registry && "
                f"npm config get strict-ssl && "
                f"echo '--- env proxy ---' && "
                f"env | grep -iE 'proxy|npm_config' | head -10 && "
                f"npm install -g cline@{ver} --cache /tmp/npm-cache-cline 2>&1 || "
                f"  (echo '=== NPM DEBUG LOG ===' && "
                f"   cat /root/.npm/_logs/*debug*.log 2>/dev/null | tail -40 && "
                f"   exit 1)"
            ),
        )
        # Verify installation
        result = await environment.exec(command="cline --version")
        if result.return_code != 0:
            raise RuntimeError(f"Cline install failed: {result.stderr}")
        self._version = result.stdout.strip()

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        """Run Cline headlessly with the task instruction.

        Preserves native tool loop: Cline's --json mode outputs each tool call
        and result, which we capture into the trajectory.
        """
        _task_cfg = getattr(environment, "task_env_config", None)
        cwd = str(getattr(_task_cfg, "workdir", None) or "/root")

        # Configure the openai-compatible provider with baseUrl via `cline auth`.
        # Cline does NOT read OPENAI_BASE_URL from env (0 occurrences in source),
        # and it overwrites any pre-created providers.json on startup.  The only
        # way to persist baseUrl is via `cline auth -b <url>`, which writes it
        # to providers.json settings.  We run auth first, then run the task
        # WITHOUT -k (key already saved by auth) to avoid overwriting baseUrl.
        # NOTE: `cline auth` uses -p (lowercase) for --provider, while the
        # main `cline` command uses -P (uppercase).  See `cline auth --help`.
        auth_cmd = (
            f"cline auth "
            f"-p openai "
            f"-k {shlex.quote(self._tb_api_key)} "
            f"-m {shlex.quote(self._tb_model)} "
            f"-b {shlex.quote(self._tb_base_url)} "
            f"--data-dir {shlex.quote(self._data_dir)}"
        )
        env = self._env_for_harness()
        auth_result = await environment.exec(command=auth_cmd, env=env)
        if auth_result.return_code != 0:
            raise RuntimeError(
                f"Cline auth failed (exit {auth_result.return_code}): "
                f"{(auth_result.stderr or '')[:500]}"
            )

        cmd = (
            f"cline -c {shlex.quote(cwd)} "
            f"--data-dir {shlex.quote(self._data_dir)} "
            f"-P openai -m {shlex.quote(self._tb_model)} "
            f"--auto-approve true --compaction basic "
            f"--thinking {shlex.quote(self._thinking)} --json "
            f"{shlex.quote(instruction)}"
        )

        result = await environment.exec(
            command=cmd,
            env=env,
            timeout_sec=self._timeout,
        )

        # Populate context with results
        context.metadata = {
            "stdout": result.stdout or "",
            "stderr": result.stderr or "",
            "exit_code": result.return_code,
        }

        # Cline may exit with code 1 on RECOVERABLE gateway/protocol errors
        # (ECONNRESET, "Model ended without a recognized finish reason") even
        # after producing substantial work — files written, many tool-call
        # iterations, and a final ``run_result`` event in stdout.  Previously
        # ANY non-zero exit raised RuntimeError, which made harbor skip the
        # verifier entirely => reward 0 regardless of actual output files.
        # (Trace evidence 2026-11-07: 66/66 TB4 trials errored on exit 1 with
        #  ECONNRESET / finish-reason; cline had run 10 iterations, 264K
        #  input tokens, 22K output tokens.)
        #
        # Fix: only raise (skip verifier) when cline produced NO run_result
        # event (genuine crash / no output).  When a run_result exists, log a
        # warning in metadata and let the verifier grade the actual task
        # output files (e.g. /app/results.txt) — the verifier runs in a
        # separate container and is independent of cline's exit code.
        if result.return_code != 0:
            stdout = result.stdout or ""
            has_run_result = '"run_result"' in stdout
            if not has_run_result:
                raise RuntimeError(
                    f"Cline-patched exited with code {result.return_code} "
                    f"with no run_result event: "
                    f"{(result.stderr or '')[:500]}"
                )
            # Agent produced a run_result despite non-zero exit (e.g.
            # ECONNRESET / unrecognised finish reason from the gateway).
            # Record a warning but allow the verifier to grade output files.
            context.metadata["exit_warning"] = (
                f"Cline exited with code {result.return_code} but produced "
                f"a run_result; verifier will grade output files. "
                f"stderr={(result.stderr or '')[:200]}"
            )
