"""Qiming pier agent adapter for DeepSWE.

Qiming is installed at image-build time via ``git clone`` of the host remote
``https://github.com/foamliu/Qiming.git`` (``--lang`` support is committed as
``08a3ec3`` and pushed, so a fresh clone == host source).  Bun is installed via
npm.  This avoids ``pier run --mounts-json``, which *replaces* the default
``/logs/{agent,verifier,artifacts}`` bind-mounts and would break the verifier's
``[[verifier.collect]]`` (``git diff > /logs/artifacts/model.patch``).

Run::

    bun run ~/qiming/packages/cli/src/index.ts -p <instruction> --cwd <cwd> --lang en --json
"""

from __future__ import annotations

import json
import shlex
from typing import Any

from pier.agents.installed.base import with_prompt_template
from pier.environments.base import BaseEnvironment
from pier.models.agent.context import AgentContext
from pier.models.agent.install import AgentInstallSpec, InstallStep

from deepswe_agents._base import GwProxyInstalledAgent

QIMING_REPO = "https://github.com/foamliu/Qiming.git"
QIMING_DIR = "~/qiming"
QIMING_BIN = f"bun run {QIMING_DIR}/packages/cli/src/index.ts"


class QimingAgent(GwProxyInstalledAgent):
    """Qiming harness adapter (DeepSWE)."""

    def __init__(self, *args, lang: str = "en", **kwargs):
        super().__init__(*args, **kwargs)
        self._lang = lang or "en"

    @staticmethod
    def name() -> str:
        return "qiming"

    def install_spec(self) -> AgentInstallSpec:
        return AgentInstallSpec(
            agent_name=self.name(),
            version=self._version,
            steps=[
                InstallStep(
                    user="root",
                    env={"DEBIAN_FRONTEND": "noninteractive"},
                    run="apt-get update && apt-get install -y curl git",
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
                        "npm i -g bun && "
                        f"git clone --depth 1 {QIMING_REPO} {QIMING_DIR} && "
                        f"cd {QIMING_DIR} && bun install && "
                        "bun --version"
                    ),
                ),
            ],
            verification_command=(
                f"test -f {QIMING_DIR}/packages/cli/src/index.ts && "
                ". ~/.nvm/nvm.sh; bun --version"
            ),
        )

    @with_prompt_template
    async def run(
        self, instruction: str, environment: BaseEnvironment, context: AgentContext
    ) -> None:
        cwd = self.workdir(environment)
        base_url = self._gw_base_url()
        api_key = self._gw_api_key()
        model = self.command_model

        cfg = {
            "provider": "openai",
            "model": model,
            "apiBase": base_url,
            "apiKey": api_key,
            "maxOutputTokens": 32000,
            "maxTurns": 400,
            "bashTimeoutMs": 600000,
            "toolOutputMaxChars": 60000,
            "statusLine": True,
            "contextWindow": 1000000,
        }
        cfg_json = json.dumps(cfg, indent=2)

        env = self.build_process_env({"QIMING_HOME": "/tmp/qiming_home"})

        write = await self.exec_as_agent(
            environment,
            command=(
                f"cat > {shlex.quote(cwd + '/qiming.json')} "
                f"<<'QCFG_EOF'\n{cfg_json}\nQCFG_EOF\n"
                f"test -s {shlex.quote(cwd + '/qiming.json')} && echo WROTE || echo FAIL"
            ),
            env=env,
        )
        if "WROTE" not in (write.stdout or ""):
            raise RuntimeError("failed to write qiming.json inside container")

        cmd = (
            f"{QIMING_BIN} -p {shlex.quote(instruction)} "
            f"--cwd {shlex.quote(cwd)} --lang {shlex.quote(self._lang)} --json"
        )

        result = await self.exec_as_agent(environment, command=cmd, env=env)

        context.metadata = {
            "stdout": result.stdout or "",
            "stderr": result.stderr or "",
            "exit_code": result.return_code,
            "qiming_home": "/tmp/qiming_home",
        }

        if result.return_code != 0:
            context.metadata["exit_warning"] = (
                f"Qiming exited with code {result.return_code}; "
                f"verifier will grade output files. "
                f"stderr={(result.stderr or '')[:200]}"
            )

        await self._archive_stdout(
            environment, self.name(), result.stdout or "", result.stderr or ""
        )

    def populate_context_post_run(self, context: AgentContext) -> None:
        # Token/API accounting is derived from the gw_proxy usage sidecar at
        # report time; qiming's --json stream does not reliably emit tokens.
        path = self._local_stdout_path(self.name())
        if path.exists():
            try:
                data = path.read_text()
                if "n_tokens" in data or "usage" in data:
                    context.metadata = context.metadata or {}
                    context.metadata["stdout_file"] = str(path)
            except OSError:
                pass
