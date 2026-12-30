"""Shared base for DeepSWE pier agent adapters.

Wraps ``pier.agents.installed.base.BaseInstalledAgent`` with the pieces common to
the qiming / cline / pi harnesses:

* ``gw_proxy`` routing — the model is reached through a host gw_proxy (bound to
  ``0.0.0.0`` on a high port) so token/API usage can be recorded by a sidecar.
  The adapter reads ``OPENAI_BASE_URL`` / ``OPENAI_API_KEY`` (injected via
  ``--ae``) and exposes the host IP to pier's egress-proxy allowlist so the
  no-network container can reach it.
* trace archival — harness stdout is tee'd to ``/logs/agent/<name>.stdout.txt``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pier.agents.installed.base import BaseInstalledAgent
from pier.agents.network import allowlist_from_urls
from pier.models.agent.network import NetworkAllowlist


# nvm is installed at image-build time under ``$HOME/.nvm`` (root), but the
# runtime ``exec`` shell does NOT source ``nvm.sh``, so ``npm i -g`` binaries
# (cline / pi) are not on PATH (bun happens to be reachable via ``$HOME/.bun``).
# Prefix every harness run command with this to bring node 22 (and its global
# bin dir) into PATH — matches harbor's ``installed/opencode.py`` pattern.
NVM_SETUP = (
    'export NVM_DIR="$HOME/.nvm"; '
    '[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"; '
    "nvm use 22 >/dev/null 2>&1 || true"
)


class GwProxyInstalledAgent(BaseInstalledAgent):
    """Base for harnesses that reach a model via the host gw_proxy."""

    DUMMY_KEY = "dummy-key-for-proxy"

    @property
    def command_model(self) -> str:
        """Model name as passed to the harness CLI (no ``provider/`` prefix)."""
        return self.model_name.split("/")[-1] if self.model_name else ""

    def _gw_base_url(self) -> str | None:
        return self._get_env("OPENAI_BASE_URL")

    def _gw_api_key(self) -> str:
        return self._get_env("OPENAI_API_KEY") or self.DUMMY_KEY

    def workdir(self, environment: Any) -> str:
        return str(
            getattr(getattr(environment, "task_env_config", None), "workdir", None)
            or "/app"
        )

    def network_allowlist(self) -> NetworkAllowlist:
        base_url = self._gw_base_url()
        if base_url:
            return allowlist_from_urls([base_url])
        return NetworkAllowlist()

    async def _archive_stdout(
        self, environment: Any, name: str, stdout: str, stderr: str
    ) -> None:
        """Tee harness stdout/stderr into the agent log dir for trace archival."""
        blob = (
            "===== STDOUT =====\n"
            f"{stdout or ''}\n"
            "===== STDERR =====\n"
            f"{stderr or ''}\n"
        )
        escaped = blob.replace("'", "'\\''")
        try:
            await self.exec_as_agent(
                environment,
                command=(
                    f"mkdir -p /logs/agent && "
                    f"printf '%s' '{escaped}' > /logs/agent/{name}.stdout.txt"
                ),
            )
        except Exception:
            # Archive is best-effort; never fail the trial over a log write.
            self.logger.debug("Failed to archive %s stdout", name, exc_info=True)

    def _local_stdout_path(self, name: str) -> Path:
        return self.logs_dir / f"{name}.stdout.txt"
