"""Pi adapter for Terminal-Bench 2.0.

Preserves the native Pi coding-agent tool loop (shell / file edits /
multi-turn).  Uses ``pi -p`` print mode via bun, same as SWE-bench
PiDriver.

Install: npm install -g @earendil-works/pi-coding-agent (requires Node >=22)
Run:     pi -p --provider gw --model kimi-k2.6-cloud --api-key <key> <instruction>

Note: package was renamed from the deprecated ``@fleetagent`` package to
``@earendil-works/pi-coding-agent`` (v1.6.1) per user order 令 F.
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


class PiTBOptions(InstalledAgentOptions):
    """Options for the Pi Terminal-Bench adapter."""

    pi_version: Annotated[
        str | None,
        Cli("--pi-version", fallback="PI_TB_VERSION"),
    ] = Field(
        default=None,
        description="npm version of @earendil-works/pi-coding-agent.",
    )
    timeout: Annotated[
        int | None,
        Cli("--timeout", fallback="PI_TB_TIMEOUT"),
    ] = Field(default=None, description="Pi timeout in seconds.")


class PiTB(TBBaseAgent):
    """Pi harness adapter for Terminal-Bench 2.0.

    Native tool loop preserved: Pi's print mode (-p) processes the prompt
    and iterates through tool calls autonomously, then exits.
    Provider/model come from ~/.pi/agent/models.json (gw provider → gateway).
    """

    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        opts = self._opts(PiTBOptions, kwargs)
        self._pi_version = opts.pi_version or "1.6.1"
        self._timeout = opts.timeout or TB_AGENT_TIMEOUT

    @staticmethod
    @override
    def name() -> str:
        return "pi"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        """Install Pi coding-agent inside the Docker container via npm."""
        await self._install_node(environment)
        await self.exec_as_root(
            environment,
            command=(
                f"npm install -g --ignore-scripts "
                f"@earendil-works/pi-coding-agent@{self._pi_version} 2>&1 | tail -5"
            ),
        )
        result = await environment.exec(
            command="pi --version 2>&1 || node $(npm root -g)/@earendil-works/pi-coding-agent/dist/cli.js --version 2>&1 || true"
        )
        self._version = result.stdout.strip() or "unknown"

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        """Run Pi headlessly with the task instruction."""
        _task_cfg = getattr(environment, "task_env_config", None)
        cwd = str(getattr(_task_cfg, "workdir", None) or "/root")

        # Write models.json with gw provider pointing at the gateway.
        # Schema MUST match the proven host config (~/.pi/agent/models.json "gw"
        # provider used for the successful SWE-bench 7x300 — verified 2026-10-19):
        #   - key is ``baseUrl`` (camelCase), NOT ``baseURL`` (Gen4 used the wrong
        #     key -> "Unknown provider 'gw'").
        #   - ``apiKey`` is inline on the provider (the CLI --api-key is a dummy;
        #     gw_proxy injects the real key upstream, but pi requires the field to
        #     exist in models.json to register the provider).
        #   - ``models`` is a REQUIRED array; without it pi does not register the
        #     provider's model and rejects ``--model kimi-k2.6-cloud``.
        #   - ``compat.supportsReasoningEffort: false`` mirrors the gateway, which
        #     422s on reasoning_effort (same as supportsDeveloperRole).
        models_config = (
            f'{{\n'
            f'  "providers": {{\n'
            f'    "gw": {{\n'
            f'      "baseUrl": "{TB_GW_PROXY_URL}",\n'
            f'      "api": "openai-completions",\n'
            f'      "apiKey": "{TB_DUMMY_KEY}",\n'
            f'      "compat": {{\n'
            f'        "supportsDeveloperRole": false,\n'
            f'        "supportsReasoningEffort": false\n'
            f'      }},\n'
            f'      "models": [\n'
            f'        {{\n'
            f'          "id": "{TB_MODEL}",\n'
            f'          "name": "kimi-k2.6-cloud (via gw_proxy)",\n'
            f'          "reasoning": false,\n'
            f'          "input": ["text"],\n'
            f'          "contextWindow": 131072,\n'
            f'          "maxTokens": 8192\n'
            f'        }}\n'
            f'      ]\n'
            f'    }}\n'
            f'  }}\n'
            f'}}\n'
        )
        # models.json MUST live at $HOME/.pi/agent so pi registers the gw
        # provider.  ADB runs the agent as uid 1000 (HOME=/home/agent), TB
        # 2.1/4.0 as root (HOME=/root) — writing a fixed /root path fails for
        # non-root agents (docker compose cp ENOENT → "Unknown provider gw").
        home_res = await environment.exec(
            command='getent passwd "$(id -u)" | cut -d: -f6'
        )
        home = (home_res.stdout or "").strip() or "/root"
        # FIX (2026-12-31): upload_file docker-cp's the config AS ROOT
        # (root:root 0600), so a non-root ADB agent (uid 1000) cannot READ it —
        # pi then reports "Unknown provider gw".  Write the config via a `cat`
        # heredoc AS the agent user (same proven pattern as qiming.py) so file
        # ownership matches the running uid.
        write_result = await environment.exec(
            command=(
                f"mkdir -p {home}/.pi/agent && "
                f"cat > {home}/.pi/agent/models.json <<'PMF_EOF'\n"
                f"{models_config}\n"
                f"PMF_EOF\n"
                f"test -s {home}/.pi/agent/models.json && echo WROTE || echo FAIL"
            )
        )
        if "WROTE" not in (write_result.stdout or ""):
            raise RuntimeError("failed to write models.json inside container")

        # Try pi directly, fall back to node cli.js.  --api-key is a DUMMY key;
        # the real key is injected by gw_proxy (which pi reaches via baseURL).
        cmd = (
            f"cd {shlex.quote(cwd)} && "
            f"(pi -p --provider gw --model {shlex.quote(self._tb_model)} "
            f"--api-key {shlex.quote(TB_DUMMY_KEY)} "
            f"{shlex.quote(instruction)}) || "
            f"(node /usr/local/lib/node_modules/@earendil-works/pi-coding-agent/dist/cli.js "
            f"-p --provider gw --model {shlex.quote(self._tb_model)} "
            f"--api-key {shlex.quote(TB_DUMMY_KEY)} "
            f"{shlex.quote(instruction)})"
        )
        env = self._env_for_harness(extra={
            "PI_OFFLINE": "1",
            "PI_SKIP_VERSION_CHECK": "1",
            # Route through the local gw_proxy (developer->system rewrite + key inject).
            "OPENAI_API_KEY": TB_DUMMY_KEY,
            "OPENAI_BASE_URL": TB_GW_PROXY_URL,
            # Pin HOME so pi's os.homedir() resolves to the exact dir where
            # models.json was uploaded (a stale /root env would point elsewhere).
            "HOME": home,
            "no_proxy": "127.0.0.1,localhost",
            "NO_PROXY": "127.0.0.1,localhost",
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

        # FIX (2026-11-15, R2530): Same fix as claude_code.py (R2498) and
        # opencode.py (R2530) — do NOT raise RuntimeError on non-zero exit.
        # The verifier is the ground truth and should ALWAYS run so the reward
        # reflects the actual workspace state, not the CLI exit code.  The exit
        # code is preserved in context.metadata (above) for diagnosis.
