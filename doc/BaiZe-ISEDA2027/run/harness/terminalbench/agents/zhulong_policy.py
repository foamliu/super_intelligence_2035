"""Zhulong with agent-policy-engine plugin adapter for Terminal-Bench 2.1.

Same Zhulong CLI as ``zhulong.py``, but loads the ``agent-policy-engine``
plugin (fail-closed policy enforced on every tool call).  Mirrors SWE-bench
``run_single.py:run_zhulong_policy``: sets ``CLINE_REQUIRED_PLUGINS`` +
``CLINE_AGENT_POLICY_PATH`` + ``CLINE_DIR``.

Policy template (allowed tools / script roots / audit) is embedded and
instantiated per trial with the container workdir + audit path.
"""

from __future__ import annotations

import shlex
from typing import Any, override

from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from terminalbench.agents.zhulong import Zhulong, ZHULONG_BIN

#: Policy plugin dir mounted read-only (overlay mounts host
#: /nas_train/app.e0031982/harness_work/cline_policy_home -> /opt/cline_policy_home:ro).
POLICY_HOME = "/opt/cline_policy_home"

#: agent-policy-template.json (host) instantiated per trial with workdir/audit.
_POLICY_TEMPLATE = """{
	"version": 1,
	"allowedTools": [
		"apply_patch",
		"ask_followup_question",
		"editor",
		"read_files",
		"get_agent_policy_status",
		"list_allowed_files",
		"run_approved_command",
		"search_codebase",
		"skills",
		"submit_and_exit"
	],
	"allowedScriptRoots": ["{WORKDIR}"],
	"readableRoots": ["{WORKDIR}"],
	"writableRoots": ["{WORKDIR}"],
	"profiles": [
		{
			"id": "bash-runner",
			"description": "Execute any .sh file within the repo root",
			"executable": "/bin/bash",
			"script": ":dynamic",
			"sha256": ":dynamic",
			"cwd": "{WORKDIR}",
			"args": [],
			"timeoutMs": 120000,
			"expectedExecutableOwnerUid": 0,
			"allowAgentRuntimeUid": true,
			"allowGroupWritable": true,
			"notInheritEnv": [],
			"roles": [],
			"approvalRequired": false,
			"forceSha256": false,
			"dynamic": true,
			"dynamicFileRoots": ["{WORKDIR}"],
			"dynamicFileExtensions": [".sh"]
		}
	],
	"audit": {
		"path": "{AUDIT_PATH}",
		"required": false
	}
}"""


class ZhulongPolicy(Zhulong):
    """Zhulong harness adapter with the agent-policy-engine plugin."""

    @staticmethod
    @override
    def name() -> str:
        return "zhulong-policy"

    @override
    async def install(self, environment: BaseEnvironment) -> None:
        await super().install(environment)
        check = await environment.exec(
            command=(
                "test -f /opt/cline_policy_home/plugins/agent-policy-engine/index.ts "
                "&& echo yes || echo no"
            ),
        )
        if check.return_code != 0 or "yes" not in (check.stdout or ""):
            raise RuntimeError(
                "agent-policy-engine plugin not mounted at "
                "/opt/cline_policy_home/plugins/agent-policy-engine; "
                "add overlay volume "
                "/nas_train/app.e0031982/harness_work/cline_policy_home:"
                "/opt/cline_policy_home:ro"
            )

    @override
    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        _task_cfg = getattr(environment, "task_env_config", None)
        cwd = str(getattr(_task_cfg, "workdir", None) or "/root")
        audit_path = "/tmp/zhulong_policy_audit.ndjson"
        policy_path = "/tmp/agent-policy.json"

        # Instantiate the policy template with the container workdir + audit path.
        policy_json = (
            _POLICY_TEMPLATE.replace("{WORKDIR}", cwd)
            .replace("{AUDIT_PATH}", audit_path)
        )
        write_result = await environment.exec(
            command=f"cat > {shlex.quote(policy_path)} <<'POLICY_EOF'\n{policy_json}\nPOLICY_EOF\n"
            f"test -s {shlex.quote(policy_path)} && echo WROTE || echo FAIL"
        )
        if "WROTE" not in (write_result.stdout or ""):
            raise RuntimeError("failed to write policy file inside container")

        auth_cmd = (
            f"{ZHULONG_BIN} auth "
            f"-p openai-compatible "
            f"-k {shlex.quote(self._tb_api_key)} "
            f"-m {shlex.quote(self._tb_model)} "
            f"-b {shlex.quote(self._tb_base_url)} "
            f"--data-dir {shlex.quote(self._data_dir)}"
        )
        env = self._env_for_harness(extra={
            "CLINE_DIR": POLICY_HOME,
            "CLINE_REQUIRED_PLUGINS": "agent-policy-engine",
            "CLINE_AGENT_POLICY_PATH": policy_path,
        })
        auth_result = await environment.exec(command=auth_cmd, env=env)
        if auth_result.return_code != 0:
            raise RuntimeError(
                f"Zhulong-policy auth failed (exit {auth_result.return_code}): "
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
            "policy_audit_path": audit_path,
        }

        if result.return_code != 0:
            stdout = result.stdout or ""
            has_run_result = '"run_result"' in stdout
            if not has_run_result:
                raise RuntimeError(
                    f"Zhulong-policy exited with code {result.return_code} "
                    f"with no run_result event: "
                    f"{(result.stderr or '')[:500]}"
                )
            context.metadata["exit_warning"] = (
                f"Zhulong-policy exited with code {result.return_code} but "
                f"produced a run_result; verifier will grade output files."
            )
