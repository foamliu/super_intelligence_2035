"""Pi pier agent adapter for DeepSWE.

Installs ``@earendil-works/pi-coding-agent`` (v1.6.1, renamed from the
deprecated ``@fleetagent`` package) via nvm + npm and runs it in print mode
with a ``gw`` provider pointing at the host gw_proxy::

    bun <npm-global>/@earendil-works/pi-coding-agent/dist/cli.js \
        -p --provider gw --model <model> --api-key <dummy> <instruction>
"""

from __future__ import annotations

import shlex
from typing import Any

from pier.agents.installed.base import with_prompt_template
from pier.environments.base import BaseEnvironment
from pier.models.agent.context import AgentContext
from pier.models.agent.install import AgentInstallSpec, InstallStep

from deepswe_agents._base import NVM_SETUP, GwProxyInstalledAgent

# Package was renamed from ``@fleetagent/pi-coding-agent`` to
# ``@earendil-works/pi-coding-agent`` (v1.6.1) per user order 令 F.
PI_PACKAGE = "@earendil-works/pi-coding-agent"
PI_VERSION = "1.6.1"


class PiAgent(GwProxyInstalledAgent):
    """Pi harness adapter (DeepSWE)."""

    def __init__(self, *args, pi_version: str = PI_VERSION, **kwargs):
        super().__init__(*args, **kwargs)
        self._pi_version = pi_version or PI_VERSION

    @staticmethod
    def name() -> str:
        return "pi"

    def install_spec(self) -> AgentInstallSpec:
        version_spec = f"@{self._pi_version}" if self._pi_version != "latest" else ""
        return AgentInstallSpec(
            agent_name=self.name(),
            version=self._version,
            steps=[
                InstallStep(
                    user="root",
                    env={"DEBIAN_FRONTEND": "noninteractive"},
                    run="apt-get update && apt-get install -y curl",
                ),
                InstallStep(
                    user="agent",
                    run=(
                        "set -euo pipefail; "
                        "curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.2/install.sh | bash && "
                        'export NVM_DIR="$HOME/.nvm" && '
                        '\\. "$NVM_DIR/nvm.sh" || true && '
                        "command -v nvm &>/dev/null || { echo 'Error: NVM failed to load' >&2; exit 1; } && "
                        "nvm install 22 && npm -v && "
                        f"npm i -g --ignore-scripts {PI_PACKAGE}{version_spec}"
                    ),
                ),
            ],
            verification_command=(
                f". ~/.nvm/nvm.sh; node $(npm root -g)/{PI_PACKAGE}/dist/cli.js --version 2>&1 || true"
            ),
        )

    def _models_config(self, base_url: str, api_key: str, model: str) -> str:
        return (
            "{\n"
            '  "providers": {\n'
            '    "gw": {\n'
            f'      "baseUrl": "{base_url}",\n'
            '      "api": "openai-completions",\n'
            f'      "apiKey": "{api_key}",\n'
            '      "compat": {\n'
            '        "supportsDeveloperRole": false,\n'
            '        "supportsReasoningEffort": false\n'
            '      },\n'
            '      "models": [\n'
            '        {\n'
            f'          "id": "{model}",\n'
            f'          "name": "{model} (via gw_proxy)",\n'
            '          "reasoning": false,\n'
            '          "input": ["text"],\n'
            '          "contextWindow": 262144,\n'
            '          "maxTokens": 32768\n'
            '        }\n'
            '      ]\n'
            '    }\n'
            '  }\n'
            '}\n'
        )

    @with_prompt_template
    async def run(
        self, instruction: str, environment: BaseEnvironment, context: AgentContext
    ) -> None:
        cwd = self.workdir(environment)
        base_url = self._gw_base_url()
        api_key = self._gw_api_key()
        model = self.command_model

        models_json = self._models_config(base_url or "", api_key, model)
        escaped = models_json.replace("'", "'\\''")
        await self.exec_as_agent(
            environment,
            command=(
                f"mkdir -p /root/.pi/agent && "
                f"printf '%s' '{escaped}' > /root/.pi/agent/models.json"
            ),
        )

        env = self.build_process_env(
            {
                "PI_OFFLINE": "1",
                "PI_SKIP_VERSION_CHECK": "1",
                "OPENAI_API_KEY": api_key,
                "OPENAI_BASE_URL": base_url or "",
                "no_proxy": "127.0.0.1,localhost",
                "NO_PROXY": "127.0.0.1,localhost",
            }
        )

        cmd = (
            f"{NVM_SETUP}; "
            f"PI_CLI=\"$(npm root -g)/{PI_PACKAGE}/dist/cli.js\"; "
            f"cd {shlex.quote(cwd)} && "
            f"bun \"$PI_CLI\" -p --provider gw --model {shlex.quote(model)} "
            f"--api-key {shlex.quote(api_key)} "
            f"{shlex.quote(instruction)}"
        )

        result = await self.exec_as_agent(environment, command=cmd, env=env)

        context.metadata = {
            "stdout": result.stdout or "",
            "stderr": result.stderr or "",
            "exit_code": result.return_code,
        }

        # Non-zero exit is not fatal: the verifier grades the workspace state.
        if result.return_code != 0:
            context.metadata["exit_warning"] = (
                f"Pi exited with code {result.return_code}; "
                f"verifier will grade output files. "
                f"stderr={(result.stderr or '')[:200]}"
            )

        await self._archive_stdout(
            environment, self.name(), result.stdout or "", result.stderr or ""
        )

    def populate_context_post_run(self, context: AgentContext) -> None:
        path = self._local_stdout_path(self.name())
        if path.exists():
            try:
                context.metadata = context.metadata or {}
                context.metadata["stdout_file"] = str(path)
            except OSError:
                pass
