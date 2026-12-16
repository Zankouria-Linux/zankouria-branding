#!/usr/bin/env python3
"""Pruebas estáticas y fail-closed de los workflows CI de zankouria-branding."""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_CLEAN = ROOT / ".github/workflows/clean-chroot-build.yml"
WORKFLOW_CI = ROOT / ".github/workflows/ci.yml"


def load_workflow(path):
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or "jobs" not in doc:
        raise AssertionError(f"{path} no es un workflow YAML con jobs")
    return doc


def trigger(doc):
    # PyYAML interpreta la clave YAML 1.1 'on' como booleano True.
    for key in ("on", True):
        if key in doc:
            return doc[key]
    raise AssertionError("trigger ausente")


def walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(key, str):
                yield key
            yield from walk_strings(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from walk_strings(value)


def run_blocks(doc):
    blocks = []
    for job in doc.get("jobs", {}).values():
        for step in job.get("steps", []):
            if "run" in step:
                blocks.append(step["run"])
    return blocks


class WorkflowYamlTest(unittest.TestCase):
    def test_only_reviewed_workflows_exist(self):
        workflows = sorted(
            path.name for path in (ROOT / ".github/workflows").iterdir()
            if path.is_file()
        )
        self.assertEqual(workflows, ["ci.yml", "clean-chroot-build.yml"])

    def test_yaml_parse_and_shell_syntax(self):
        with tempfile.TemporaryDirectory(prefix="zankouria-bashn-") as tmp:
            for workflow in (WORKFLOW_CLEAN, WORKFLOW_CI):
                doc = load_workflow(workflow)
                blocks = run_blocks(doc)
                self.assertTrue(blocks, workflow)
                for index, block in enumerate(blocks):
                    script = Path(tmp) / f"{workflow.stem}-{index}.sh"
                    script.write_text(block, encoding="utf-8")
                    proc = subprocess.run(
                        ["bash", "-n", str(script)],
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        f"{workflow.name} bloque {index}: {proc.stderr}",
                    )


class CleanChrootStubTest(unittest.TestCase):
    def setUp(self):
        self.doc = load_workflow(WORKFLOW_CLEAN)
        self.job = self.doc["jobs"]["contract-gate"]
        self.joined = "\n".join(walk_strings(self.doc))

    def gate_script(self):
        step = next(
            step
            for step in self.job["steps"]
            if "gate" in step.get("name", "").lower()
        )
        return step["run"]

    def run_gate(self, build_enabled):
        env = os.environ.copy()
        if build_enabled is None:
            env.pop("BUILD_ENABLED", None)
        else:
            env["BUILD_ENABLED"] = build_enabled
        return subprocess.run(
            ["bash", "-c", self.gate_script()],
            capture_output=True,
            text=True,
            env=env,
        )

    def test_trigger_and_main_only_guard(self):
        trig = trigger(self.doc)
        self.assertEqual(list(trig.keys()), ["workflow_dispatch"])
        inputs = trig["workflow_dispatch"]["inputs"]
        self.assertEqual(
            set(inputs.keys()),
            {
                "linux_build_sha",
                "arch_snapshot_id",
                "arch_snapshot_dir",
                "arch_snapshot_lock",
            },
        )
        for spec in inputs.values():
            self.assertEqual(spec.get("type"), "string")
            self.assertTrue(spec.get("required"))
        self.assertEqual(
            self.job.get("if"), "${{ github.ref == 'refs/heads/main' }}"
        )
        self.assertEqual(list(self.doc["jobs"].keys()), ["contract-gate"])
        self.assertIn("concurrency", self.doc)
        self.assertFalse(self.doc["concurrency"].get("cancel-in-progress", True))

    def test_disabled_stub_has_no_privileged_or_untrusted_path(self):
        self.assertEqual(self.doc.get("permissions"), {})
        self.assertEqual(self.job.get("permissions"), {})
        self.assertEqual(self.job.get("runs-on"), "ubuntu-latest")
        self.assertLessEqual(self.job.get("timeout-minutes", 999), 15)
        self.assertEqual(
            self.job.get("env", {}).get("ZANKOURIA_CLEAN_CHROOT_BUILD_ENABLED"),
            "false",
        )
        self.assertNotIn("environment", self.job)
        for step in self.job["steps"]:
            self.assertNotIn("uses", step)
            self.assertNotIn("with", step)
        self.assertNotIn("${{ inputs.", self.joined)
        self.assertNotIn("${{ github.event", self.joined)
        forbidden = (
            "pull_request_target",
            "pull_request",
            "push",
            "secrets.",
            "${{ secrets",
            "self-hosted",
            "--privileged",
            "privileged",
            "docker",
            "container",
            "upload-artifact",
            "upload",
            "gh release",
            "action-gh-release",
            "create-release",
            "publish",
            "make ",
            "makepkg",
            "checkout",
            "zankouria-linux",
            "zankouria-dev-key",
            "ZANKOURIA_DEV_KEY_FILE",
            "release_ready=true",
            "result=pass",
            "verification.performed=true",
        )
        for item in forbidden:
            self.assertNotIn(item, self.joined)

    def test_gate_always_fails_closed_with_clear_message(self):
        for value in ("true", "1", "", None):
            proc = self.run_gate(value)
            self.assertEqual(proc.returncode, 1, f"BUILD_ENABLED={value!r}")
            output = proc.stdout + proc.stderr
            self.assertIn("NO autorizado", output)
            self.assertIn("ZK-030/ZK-007", output)
            self.assertNotIn("build OK", output)

        proc = self.run_gate("false")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("clean-chroot build DESHABILITADO", proc.stderr)
        self.assertIn("stub fail-closed, no operativo", proc.stderr)
        self.assertIn("ZK-030/ZK-007", proc.stderr)
        self.assertIn("No se ejecuto build", proc.stderr)
        self.assertIn("no se verificaron firmas criptograficas", proc.stderr)
        self.assertIn("no se publico nada", proc.stderr)


class HostedCiTest(unittest.TestCase):
    def setUp(self):
        self.doc = load_workflow(WORKFLOW_CI)
        self.job = self.doc["jobs"]["validate-hosted-nonrelease"]
        self.joined = "\n".join(walk_strings(self.doc))
        self.runs = "\n".join(
            step.get("run", "")
            for step in self.job["steps"]
            if "run" in step
        )

    def test_hosted_validation_remains_nonrelease_and_least_privilege(self):
        self.assertEqual(set(trigger(self.doc).keys()), {"push", "pull_request"})
        self.assertEqual(self.doc.get("permissions"), {})
        self.assertEqual(list(self.doc["jobs"].keys()), ["validate-hosted-nonrelease"])
        self.assertEqual(self.job.get("runs-on"), "ubuntu-latest")
        self.assertEqual(self.job.get("permissions"), {"contents": "read"})
        self.assertLessEqual(self.job.get("timeout-minutes", 999), 15)
        self.assertNotIn("environment", self.job)
        image = self.job["container"]["image"]
        self.assertRegex(image, r"^archlinux@sha256:[0-9a-f]{64}$")
        self.assertNotIn("options", self.job["container"])

        actions = [step for step in self.job["steps"] if "uses" in step]
        self.assertTrue(actions)
        for step in actions:
            self.assertRegex(step["uses"], r"^actions/checkout@[0-9a-f]{40}$")
            self.assertEqual(step.get("with", {}).get("persist-credentials"), False)
            self.assertEqual(step.get("with", {}).get("fetch-depth"), 1)

        self.assertIn("python-yaml", self.runs)
        self.assertIn("make validate", self.runs)
        self.assertIn("unittest discover -s tests/ci -v", self.runs)
        self.assertIn("su builder -s /bin/bash", self.runs)
        self.assertNotIn("make build-packages", self.runs)
        self.assertNotIn("build-packages", self.runs)

        forbidden = (
            "pull_request_target",
            "secrets.",
            "${{ secrets",
            "self-hosted",
            "--privileged",
            "privileged",
            "docker",
            "upload-artifact",
            "gh release",
            "action-gh-release",
            "create-release",
            "publish",
            "twine",
            "pacman -U",
            "release_ready=true",
            "result=pass",
        )
        for item in forbidden:
            self.assertNotIn(item, self.joined)


if __name__ == "__main__":
    unittest.main()
