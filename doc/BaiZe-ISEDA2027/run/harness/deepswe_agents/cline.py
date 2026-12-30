"""Cline pier agent adapter for DeepSWE.

Installs ``cline`` via nvm + npm (mirrors ``installed/opencode.py``) and runs it
headlessly with the same flags as the SWE-bench / Terminal-Bench cline-patched
adapter::

    cline auth -p openai -k <key> -m <model> -b <base_url> --data-dir <data_dir>
    cline -c <cwd> --data-dir <data_dir> -P openai -m <model> \
        --auto-approve true --compaction basic --thinking <thinking> --json <instruction>
"""

from __future__ import annotations

import shlex
from typing import Any

from pier.agents.installed.base import with_prompt_template
from pier.environments.base import BaseEnvironment
from pier.models.agent.context import AgentContext
from pier.models.agent.install import AgentInstallSpec, InstallStep

from deepswe_agents._base import NVM_SETUP, GwProxyInstalledAgent


class ClineAgent(GwProxyInstalledAgent):
    """Cline harness adapter (DeepSWE)."""

    def __init__(
        self,
        *args,
        cline_version: str = "latest",
        thinking: str = "medium",
        data_dir: str = "/tmp/cline_deepswe_data",
        **kwargs,
    ):
        super().__init__(*args, **kwargs)
        self._cline_version = cline_version or "latest"
        self._thinking = thinking or "medium"
        self._data_dir = data_dir or "/tmp/cline_deepswe_data"

    @staticmethod
    def name() -> str:
        return "cline"

    def install_spec(self) -> AgentInstallSpec:
        version_spec = f"@{self._cline_version}" if self._cline_version != "latest" else ""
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
                        f"npm i -g cline{version_spec} && "
                        "cline --version"
                    ),
                ),
            ],
            verification_command=". ~/.nvm/nvm.sh; cline --version",
        )

    @with_prompt_template
    async def run(
        self, instruction: str, environment: BaseEnvironment, context: AgentContext
    ) -> None:
        cwd = self.workdir(environment)
        base_url = self._gw_base_url()
        api_key = self._gw_api_key()
        model = self.command_model

        env = self.build_process_env({"CLINE_TRUST_WORKSPACE": "1"})

        auth_cmd = (
            f"{NVM_SETUP}; "
            f"cline auth "
            f"-p openai "
            f"-k {shlex.quote(api_key)} "
            f"-m {shlex.quote(model)} "
            f"-b {shlex.quote(base_url or '')} "
            f"--data-dir {shlex.quote(self._data_dir)}"
        )
        auth = await self.exec_as_agent(environment, command=auth_cmd, env=env)
        if auth.return_code != 0:
            raise RuntimeError(
                f"Cline auth failed (exit {auth.return_code}): "
                f"{(auth.stderr or '')[:500]}"
            )

        cmd = (
            f"{NVM_SETUP}; "
            f"cline -c {shlex.quote(cwd)} "
            f"--data-dir {shlex.quote(self._data_dir)} "
            f"-P openai -m {shlex.quote(model)} "
            f"--auto-approve true --compaction basic "
            f"--thinking {shlex.quote(self._thinking)} --json "
            f"{shlex.quote(instruction)}"
        )

        result = await self.exec_as_agent(environment, command=cmd, env=env)

        context.metadata = {
            "stdout": result.stdout or "",
            "stderr": result.stderr or "",
            "exit_code": result.return_code,
        }

        # Non-zero exit with a run_result event still means the agent produced
        # work (e.g. ECONNRESET on the last turn); let the verifier grade.
        if result.return_code != 0:
            stdout = result.stdout or ""
            if '"run_result"' not in stdout:
                raise RuntimeError(
                    f"Cline exited with code {result.return_code} "
                    f"with no run_result event: {(result.stderr or '')[:500]}"
                )
            context.metadata["exit_warning"] = (
                f"Cline exited with code {result.return_code} but produced "
                f"a run_result; verifier will grade output files. "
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
