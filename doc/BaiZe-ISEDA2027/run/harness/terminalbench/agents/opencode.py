"""OpenCode adapter for Terminal-Bench 2.0.

Preserves the native OpenCode tool loop (shell / file edits / multi-turn).
Uses ``opencode run`` headless mode, same as SWE-bench OpencodeDriver.

Install: download opencode binary (v1.18.27 or latest)
Run:     opencode run --dir <cwd> --model gw/kimi-k2.6-cloud --auto <instruction>
"""

from __future__ import annotations

import shlex
from typing import Annotated, Any, override

from pydantic import Field

from harbor.agents.options import Cli, InstalledAgentOptions
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from terminalbench.agents._base import (
    TBBaseAgent,
    TB_AGENT_TIMEOUT,
    TB_DUMMY_KEY,
    TB_GW_PROXY_URL,
    TB_MODEL,
)


class OpenCodeTBOptions(InstalledAgentOptions):
    """Options for the OpenCode Terminal-Bench adapter."""

    opencode_version: Annotated[
        str | None,
        Cli("--opencode-version", fallback="OPENCODE_TB_VERSION"),
    ] = Field(
        default=None,
        description="OpenCode binary version to install.",
    )
    timeout: Annotated[
        int | None,
        Cli("--timeout", fallback="OPENCODE_TB_TIMEOUT"),
    ] = Field(default=None, description="OpenCode timeout in seconds.")


class OpenCodeTB(TBBaseAgent):
    """OpenCode harness adapter for Terminal-Bench 2.0.

    Native tool loop preserved: OpenCode's run mode iterates through
    tool calls autonomously with --auto flag for non-interactive approval.
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        opts = self._opts(OpenCodeTBOptions, kwargs)
        # 锁 v1.19.6（v2.4 有 tools.edit() 不写文件 bug，2026-11-27 运维令）。
        self._opencode_version = opts.opencode_version or "1.19.6"
        self._timeout = opts.timeout or TB_AGENT_TIMEOUT
        # Provider/model format: gw/<model> per opencode.json convention
        self._opencode_model = f"gw/{self._tb_model}"

    @staticmethod
    @override
    def name() -> str:
        return "opencode"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        """Install OpenCode inside the Docker container via npm.

        The official install script (curl | bash) downloads a binary from
        GitHub releases (github.com/anomalyco/opencode/releases), which fails
        through the MITM proxy with exit 56 (NetworkConnectionError).
        npm install -g opencode-ai is the fallback path in the official script
        and works reliably with the npmmirror registry + writable prefix set
        by _install_node.
        """
        await self._install_node(environment)
        pkg = (
            f"opencode-ai@{self._opencode_version}"
            if self._opencode_version and self._opencode_version != "latest"
            else "opencode-ai"
        )
        await self.exec_as_root(
            environment,
            command=f"npm install -g {pkg} 2>&1 | tail -5",
        )
        result = await environment.exec(command="opencode --version 2>&1 || true")
        self._version = result.stdout.strip() or "unknown"

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        """Run OpenCode headlessly with the task instruction."""
        _task_cfg = getattr(environment, "task_env_config", None)
        cwd = str(getattr(_task_cfg, "workdir", None) or "/root")

        # Write opencode config with a `gw` provider pointing at the local
        # gw_proxy.  Schema mirrors the proven ~/.config/opencode/opencode.json
        # used by the SWE-bench 7x300 (npm @ai-sdk/openai-compatible + options).
        # gw_proxy rewrites developer->system and injects the real key.
        config_content = (
            f'{{\n'
            f'  "$schema": "https://opencode.ai/config.json",\n'
            f'  "provider": {{\n'
            f'    "gw": {{\n'
            f'      "npm": "@ai-sdk/openai-compatible",\n'
            f'      "name": "gw_proxy",\n'
            f'      "options": {{\n'
            f'        "baseURL": "{TB_GW_PROXY_URL}",\n'
            f'        "apiKey": "{TB_DUMMY_KEY}"\n'
            f'      }},\n'
            f'      "models": {{\n'
            f'        "{self._tb_model}": {{ "name": "{self._tb_model}", "tool_call": true }}\n'
            f'      }}\n'
            f'    }}\n'
            f'  }}\n'
            f'}}\n'
        )
        # config MUST live at $HOME/.config/opencode so opencode loads the gw
        # provider.  ADB runs the agent as uid 1000 (HOME=/home/agent), TB
        # 2.1/4.0 as root (HOME=/root) — a fixed /root path is invisible to a
        # non-root agent, so opencode falls back to the default "openai"
        # provider and hits err_1183b403.
        home_res = await environment.exec(
            command='getent passwd "$(id -u)" | cut -d: -f6'
        )
        home = (home_res.stdout or "").strip() or "/root"
        # FIX (2026-12-31): upload_file docker-cp's the config AS ROOT
        # (root:root 0600), so a non-root ADB agent (uid 1000) cannot READ it —
        # opencode then falls back to the default provider (err_XXXX "Unexpected
        # server error", 0 gw_proxy requests).  Write the config via a `cat`
        # heredoc AS the agent user (same proven pattern as qiming.py) so file
        # ownership matches the running uid.
        write_result = await environment.exec(
            command=(
                f"mkdir -p {home}/.config/opencode && "
                f"cat > {home}/.config/opencode/opencode.json <<'OCFG_EOF'\n"
                f"{config_content}\n"
                f"OCFG_EOF\n"
                f"test -s {home}/.config/opencode/opencode.json && echo WROTE || echo FAIL"
            )
        )
        if "WROTE" not in (write_result.stdout or ""):
            raise RuntimeError("failed to write opencode.json inside container")

        cmd = (
            f"opencode run "
            f"--dir {shlex.quote(cwd)} "
            f"--model {shlex.quote(self._opencode_model)} "
            f"--auto "
            f"{shlex.quote(instruction)}"
        )
        # Route through the local gw_proxy (developer->system rewrite + key inject).
        env = self._env_for_harness(extra={
            "OPENAI_API_KEY": TB_DUMMY_KEY,
            "OPENAI_BASE_URL": TB_GW_PROXY_URL,
            # Pin HOME so opencode reads config from the exact dir it was
            # uploaded to (a stale /root env would miss the gw provider).
            "HOME": home,
        })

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

        # FIX (2026-11-15, R2530): Previously any non-zero exit code raised
        # RuntimeError, which prevented the verifier from running — the same
        # bug fixed in claude_code.py (R2498).  OpenCode exits with code 1 for
        # max-turns, API errors (InvalidHTTPResponse), and other non-fatal
        # conditions; 3/20 opencode TB-2.1 rerun tasks got NA because of this.
        # The verifier is the ground truth: it should ALWAYS run so the reward
        # reflects the actual workspace state, not the CLI exit code.  The exit
        # code is preserved in context.metadata (above) for diagnosis.
