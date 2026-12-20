"""Contract tests for the exact-head vendor endpoint qualification runner."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import qualify_vendor_endpoint_contracts as qualification


class QualificationRunnerContractTests(unittest.TestCase):
    @staticmethod
    def _worker_summary(**overrides: object) -> dict[str, object]:
        summary: dict[str, object] = {
            "pattern": "test_vendor_endpoint_qualification_runner.py",
            "state": "passed",
            "tests_run": 1,
            "failures": 0,
            "errors": 0,
            "skipped": 0,
            "expected_failures": 0,
            "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }
        summary.update(overrides)
        return summary

    def test_worker_summary_writer_emits_parseable_json_with_real_newline(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vendor-endpoint-qualification-") as directory:
            path = Path(directory) / "summary.json"
            summary = {
                "pattern": "test_vendor_endpoint_qualification_runner.py",
                "state": "passed",
                "tests_run": 1,
                "failures": 0,
                "errors": 0,
                "skipped": 0,
                "expected_failures": 0,
                "unexpected_successes": 0,
                "discovery_errors": 0,
                "failure_fingerprints": [],
            }
            qualification._write_worker_summary(path, summary)
            output = path.read_text(encoding="utf-8")
            self.assertTrue(output.endswith("\n"))
            self.assertEqual(json.loads(output), summary)
            self.assertNotIn("\\n", output)

    def test_worker_summary_destination_only_allows_fresh_private_temp_files(self) -> None:
        with tempfile.TemporaryDirectory(prefix="vendor-endpoint-qualification-") as directory:
            valid = Path(directory) / "summary.json"
            self.assertTrue(qualification.safe_worker_summary_destination(valid))
            unrelated = Path(directory) / "other.json"
            self.assertFalse(qualification.safe_worker_summary_destination(unrelated))
            valid.write_text("pre-existing", encoding="utf-8")
            self.assertFalse(qualification.safe_worker_summary_destination(valid))

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            arbitrary = root / "summary.json"
            self.assertFalse(qualification.safe_worker_summary_destination(arbitrary))
            outside = root / "outside"
            outside.mkdir()
            linked_temp = root / "vendor-endpoint-qualification-linked"
            linked_temp.symlink_to(outside, target_is_directory=True)
            self.assertFalse(
                qualification.safe_worker_summary_destination(linked_temp / "summary.json")
            )

    def test_hidden_worker_cli_does_not_overwrite_arbitrary_summary_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "summary.json"
            target.write_text("preserve me", encoding="utf-8")
            rc = qualification.main([
                "--test-suite", "test_vendor_endpoint_qualification_runner.py",
                "--summary-file", str(target),
            ])
            self.assertEqual(rc, 2)
            self.assertEqual(target.read_text(encoding="utf-8"), "preserve me")

    def test_worker_discovers_tests_without_package_init(self) -> None:
        # The repository intentionally has no tests/__init__.py. Discovery with
        # top_level_dir="." made all isolated test workers fail before running.
        # Use a uniquely named package below tests/ so this nested discovery
        # cannot reuse this already-imported test module from sys.modules.
        with tempfile.TemporaryDirectory() as root_directory:
            root = Path(root_directory)
            fixture_package = root / "tests" / "worker_fixture"
            fixture_package.mkdir(parents=True)
            (fixture_package / "__init__.py").write_text("", encoding="utf-8")
            (fixture_package / "test_vendor_endpoint_qualification_runner.py").write_text(
                "import unittest\n"
                "class WorkerDiscoveryTests(unittest.TestCase):\n"
                "    def test_discovery_runs(self):\n"
                "        self.assertTrue(True)\n"
                "    def test_expected_failure_is_fingerprinted(self):\n"
                "        self.fail('synthetic failure fixture')\n",
                encoding="utf-8",
            )
            with tempfile.TemporaryDirectory(
                prefix="vendor-endpoint-qualification-"
            ) as summary_directory:
                summary_path = Path(summary_directory) / "summary.json"
                old_cwd = Path.cwd()
                old_sys_path = list(sys.path)
                try:
                    with patch.object(qualification, "ROOT", root):
                        rc = qualification._run_test_worker(
                            "test_vendor_endpoint_qualification_runner.py",
                            summary_path,
                        )
                    summary = json.loads(summary_path.read_text(encoding="utf-8"))
                    expected_id = (
                        "worker_fixture.test_vendor_endpoint_qualification_runner."
                        "WorkerDiscoveryTests.test_expected_failure_is_fingerprinted"
                    )
                    expected_fingerprint = hashlib.sha256(
                        expected_id.encode("utf-8")
                    ).hexdigest()
                    self.assertEqual(rc, 1)
                    self.assertEqual(summary["state"], "failed")
                    self.assertEqual(summary["tests_run"], 2)
                    self.assertEqual(summary["failures"], 1)
                    self.assertEqual(summary["errors"], 0)
                    self.assertEqual(summary["discovery_errors"], 0)
                    self.assertEqual(
                        summary["failure_fingerprints"], [expected_fingerprint]
                    )
                finally:
                    os.chdir(old_cwd)
                    sys.path[:] = old_sys_path

    def test_child_execution_budget_leaves_workflow_headroom(self) -> None:
        worst_case = (
            len(qualification.VALIDATORS) * qualification.VALIDATOR_TIMEOUT_SECONDS
            + len(qualification.TEST_SUITE_PATTERNS) * qualification.TEST_WORKER_TIMEOUT_SECONDS
        )
        self.assertLessEqual(worst_case, qualification.MAX_CHILD_EXECUTION_BUDGET_SECONDS)
        self.assertLess(qualification.MAX_CHILD_EXECUTION_BUDGET_SECONDS, 600)

    def test_successful_worker_exit_kills_background_descendants(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_started = root / "child-started.txt"
            marker = root / "surviving-child.txt"
            child_code = (
                "import time; from pathlib import Path; "
                f"Path({str(child_started)!r}).write_text('started', encoding='utf-8'); "
                "time.sleep(0.8); "
                f"Path({str(marker)!r}).write_text('survived', encoding='utf-8')"
            )
            parent_code = "\n".join([
                "import subprocess, sys, time",
                "from pathlib import Path",
                "subprocess.Popen([sys.executable, '-c', sys.argv[1]])",
                "deadline = time.monotonic() + 2",
                f"started = Path({str(child_started)!r})",
                "while not started.exists() and time.monotonic() < deadline:",
                "    time.sleep(0.01)",
                "assert started.exists(), 'descendant failed to start'",
                "sys.exit(0)",
            ])
            result = qualification.run_bounded_process(
                [sys.executable, "-c", parent_code, child_code],
                cwd=root,
                env=qualification.child_environment({"PATH": os.environ.get("PATH", "")}),
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3.0,
            )
            self.assertEqual(result.returncode, 0)
            self.assertTrue(child_started.is_file(), "descendant was not running before parent exit")
            time.sleep(1.0)
            self.assertFalse(marker.exists(), "a background descendant survived worker exit")

    def test_child_timeout_kills_spawned_process_group(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            child_started = root / "child-started.txt"
            marker = root / "surviving-child.txt"
            child_code = (
                "import time; from pathlib import Path; "
                f"Path({str(child_started)!r}).write_text('started', encoding='utf-8'); "
                "time.sleep(3.5); "
                f"Path({str(marker)!r}).write_text('survived', encoding='utf-8')"
            )
            parent_code = (
                "import subprocess, sys, time; "
                "subprocess.Popen([sys.executable, '-c', sys.argv[1]]); "
                "time.sleep(10)"
            )
            with self.assertRaises(subprocess.TimeoutExpired):
                qualification.run_bounded_process(
                    [sys.executable, "-c", parent_code, child_code],
                    cwd=root,
                    env=qualification.child_environment({"PATH": os.environ.get("PATH", "")}),
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=2.5,
                )
            self.assertTrue(child_started.is_file(), "descendant was not running before timeout")
            time.sleep(1.2)
            self.assertFalse(marker.exists(), "a child survived its worker's timeout")

    def test_timeout_cleanup_never_waits_without_a_deadline(self) -> None:
        class UnreapableProcess:
            pid = 4321
            returncode = None

            def __init__(self) -> None:
                self.communicate_timeouts: list[float | None] = []
                self.kill_calls = 0

            def communicate(self, timeout: float | None = None) -> tuple[None, None]:
                self.communicate_timeouts.append(timeout)
                raise subprocess.TimeoutExpired(["fake-child"], timeout)

            def poll(self) -> None:
                return None

            def kill(self) -> None:
                self.kill_calls += 1

        fake = UnreapableProcess()
        with (
            patch.object(qualification.subprocess, "Popen", return_value=fake),
            patch.object(qualification.os, "killpg", side_effect=PermissionError("denied")),
        ):
            with self.assertRaisesRegex(OSError, "could not be reaped"):
                qualification.run_bounded_process(
                    ["fake-child"],
                    cwd=Path("."),
                    env={},
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    timeout=0.1,
                )

        self.assertEqual(
            fake.communicate_timeouts,
            [0.1, qualification.PROCESS_CLEANUP_TIMEOUT_SECONDS,
             qualification.PROCESS_CLEANUP_TIMEOUT_SECONDS],
        )
        self.assertGreaterEqual(fake.kill_calls, 2)

    def test_report_writer_atomically_creates_new_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "artifacts" / "report.json"
            report = {"report_schema_version": qualification.REPORT_SCHEMA_VERSION, "status": "incomplete"}
            qualification.write_json_report_no_replace(target, report)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), report)
            self.assertTrue(target.read_bytes().endswith(b"\n"))
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)

    def test_report_writer_does_not_overwrite_target_created_after_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "artifacts" / "report.json"
            self.assertEqual(
                qualification.safe_report_destination(root, Path("artifacts/report.json")),
                (target, "artifacts/report.json"),
            )
            target.parent.mkdir()
            target.write_text("preserve this unrelated file", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                qualification.write_json_report_no_replace(
                    target,
                    {"report_schema_version": qualification.REPORT_SCHEMA_VERSION},
                )
            self.assertEqual(target.read_text(encoding="utf-8"), "preserve this unrelated file")

    def test_report_writer_rejects_parent_symlink_swap_after_preflight(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "checkout"
            root.mkdir()
            outside = root / "outside"
            outside.mkdir()
            target = root / "artifacts" / "report.json"
            self.assertEqual(
                qualification.safe_report_destination(root, Path("artifacts/report.json")),
                (target, "artifacts/report.json"),
            )
            # Simulate an attacker swapping in a parent symlink after preflight.
            (root / "artifacts").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(OSError):
                qualification.write_json_report_no_replace(
                    target,
                    {"report_schema_version": qualification.REPORT_SCHEMA_VERSION},
                )
            self.assertFalse((outside / "report.json").exists())

    def test_report_destination_only_allows_safe_new_artifact_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            expected = root / "artifacts" / "report.json"
            self.assertEqual(
                qualification.safe_report_destination(root, Path("artifacts/report.json")),
                (expected, "artifacts/report.json"),
            )
            self.assertIsNone(
                qualification.safe_report_destination(
                    root, Path("tools/qualify_vendor_endpoint_contracts.py")
                )
            )
            self.assertIsNone(
                qualification.safe_report_destination(root, Path("artifacts/report.txt"))
            )

            expected.parent.mkdir()
            expected.write_text('{"not_a_report":true}\n', encoding="utf-8")
            self.assertIsNone(
                qualification.safe_report_destination(root, Path("artifacts/report.json"))
            )
            expected.write_text(
                json.dumps({"report_schema_version": qualification.REPORT_SCHEMA_VERSION}),
                encoding="utf-8",
            )
            self.assertIsNone(
                qualification.safe_report_destination(root, Path("artifacts/report.json"))
            )

    def test_external_report_destination_cannot_overwrite_arbitrary_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "checkout"
            root.mkdir()
            arbitrary = parent / "notes.json"
            arbitrary.write_text('{"keep":"this"}\\n', encoding="utf-8")
            self.assertIsNone(
                qualification.safe_report_destination(root, arbitrary)
            )
            self.assertEqual(arbitrary.read_text(encoding="utf-8"), '{"keep":"this"}\\n')
            self.assertIsNone(
                qualification.safe_report_destination(root, parent / "notes.txt")
            )

    def test_external_report_destination_rejects_reuse_of_existing_report(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "checkout"
            root.mkdir()
            output = parent / "qualification-report.json"
            self.assertEqual(
                qualification.safe_report_destination(root, output),
                (output, None),
            )
            output.write_text(
                json.dumps({"report_schema_version": qualification.REPORT_SCHEMA_VERSION}),
                encoding="utf-8",
            )
            self.assertIsNone(qualification.safe_report_destination(root, output))

    def test_report_destination_rejects_external_symlink_into_checkout(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "checkout"
            (root / "artifacts").mkdir(parents=True)
            alias = parent / "external-alias"
            alias.symlink_to(root / "artifacts", target_is_directory=True)
            self.assertIsNone(
                qualification.safe_report_destination(root, alias / "report.json")
            )

    def test_report_destination_rejects_tracked_artifact_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tracked = root / "artifacts" / "report.json"
            tracked.parent.mkdir()
            tracked.write_text(
                json.dumps({"report_schema_version": qualification.REPORT_SCHEMA_VERSION}),
                encoding="utf-8",
            )
            commands = (
                ["git", "init", "-q"],
                ["git", "config", "user.email", "qualification-test@example.invalid"],
                ["git", "config", "user.name", "Qualification Test"],
                ["git", "add", "artifacts/report.json"],
                ["git", "commit", "-q", "-m", "tracked report fixture"],
            )
            for command in commands:
                subprocess.run(
                    command, cwd=root, check=True,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            self.assertIsNone(
                qualification.safe_report_destination(root, Path("artifacts/report.json"))
            )

    def test_report_destination_rejects_symlinked_artifact_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            outside = root / "outside"
            outside.mkdir()
            (root / "artifacts").symlink_to(outside, target_is_directory=True)
            self.assertIsNone(
                qualification.safe_report_destination(root, Path("artifacts/report.json"))
            )

    def test_manifest_digest_is_stable_across_mapping_order(self) -> None:
        left = {"b": "22", "a": "11"}
        right = {"a": "11", "b": "22"}
        self.assertEqual(qualification.manifest_digest(left), qualification.manifest_digest(right))

    def test_receipt_validator_dependencies_are_bound_into_manifest(self) -> None:
        required = {
            "tools/validate_hardware_portfolio.py",
            "tools/validate_vendor_adapter_registry.py",
            "tools/validate_vendor_operation_receipt.py",
            "schemas/vendor-operation-effect-receipt-v1.schema.json",
            "tests/fixtures/vendor-operation-effect-receipt-prepared-v1.json",
            "tests/test_vendor_operation_receipt.py",
        }
        self.assertTrue(required.issubset(set(qualification.INPUT_PATHS)))

    def test_all_invoked_code_is_bound_into_input_manifest(self) -> None:
        self.assertEqual(qualification.manifest_coverage_gaps(), [])

    def test_unmanifested_validator_or_test_suite_blocks_qualification(self) -> None:
        gaps = qualification.manifest_coverage_gaps(
            validators={"new_validator": "tools/validate_new_contract.py"},
            test_suite_patterns=("test_new_contract.py",),
            input_paths=("tools/qualify_vendor_endpoint_contracts.py",),
        )
        self.assertEqual(
            gaps,
            ["tests/test_new_contract.py", "tools/validate_new_contract.py"],
        )

    def test_input_hashes_match_sha256_of_file_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fixture.json").write_bytes(b'{"synthetic":true}\n')
            actual = qualification.input_hashes(root, ("fixture.json",))
            expected = hashlib.sha256(b'{"synthetic":true}\n').hexdigest()
            self.assertEqual(actual, {"fixture.json": expected})

    def test_manifest_hashing_rejects_file_changed_during_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "input.json"
            fixture.write_bytes(b'{"synthetic":true}\\n')
            real_read = os.read
            mutated = False

            def read_then_mutate(descriptor: int, length: int) -> bytes:
                nonlocal mutated
                chunk = real_read(descriptor, length)
                if not mutated:
                    mutated = True
                    fixture.write_bytes(b'{"synthetic":false}\\n')
                return chunk

            with patch.object(qualification.os, "read", side_effect=read_then_mutate):
                self.assertEqual(
                    qualification.input_hashes(root, ("input.json",)),
                    {"input.json": None},
                )

    def test_manifest_hashing_rejects_oversized_regular_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            oversized = root / "oversized.json"
            with oversized.open("wb") as output:
                output.truncate(qualification.MAX_MANIFEST_FILE_BYTES + 1)
            self.assertEqual(
                qualification.input_hashes(root, ("oversized.json",)),
                {"oversized.json": None},
            )

    def test_manifest_hashing_stops_if_file_grows_during_read(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "growing.json"
            fixture.write_bytes(b"x")
            real_read = os.read
            appended = False

            def read_then_grow(descriptor: int, length: int) -> bytes:
                nonlocal appended
                chunk = real_read(descriptor, length)
                if not appended:
                    appended = True
                    with fixture.open("ab") as output:
                        output.write(b"x" * (qualification.MAX_MANIFEST_FILE_BYTES + 1))
                return chunk

            with patch.object(qualification.os, "read", side_effect=read_then_grow):
                self.assertEqual(
                    qualification.input_hashes(root, ("growing.json",)),
                    {"growing.json": None},
                )

    def test_manifest_hashing_rejects_non_regular_fifo_without_blocking(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fifo = root / "input.fifo"
            os.mkfifo(fifo)
            self.assertEqual(
                qualification.input_hashes(root, ("input.fifo",)),
                {"input.fifo": None},
            )

    def test_input_tree_freeze_removes_write_bits_and_restores_modes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            item = root / "nested" / "input.json"
            item.parent.mkdir()
            item.write_text("{}\\n", encoding="utf-8")
            original_file_mode = item.stat().st_mode & 0o777
            original_directory_mode = item.parent.stat().st_mode & 0o777
            modes = qualification.make_input_tree_read_only(root, ("nested/input.json",))
            self.assertIsNotNone(modes)
            self.assertEqual(item.stat().st_mode & 0o222, 0)
            self.assertEqual(item.parent.stat().st_mode & 0o222, 0)
            self.assertTrue(qualification.restore_input_tree_permissions(root, modes or {}))
            self.assertEqual(item.stat().st_mode & 0o777, original_file_mode)
            self.assertEqual(item.parent.stat().st_mode & 0o777, original_directory_mode)

    def test_input_tree_freeze_rejects_symlinked_manifest_input(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "actual.json"
            target.write_text("{}\\n", encoding="utf-8")
            link = root / "input.json"
            link.symlink_to(target)
            self.assertIsNone(
                qualification.make_input_tree_read_only(root, ("input.json",))
            )

    def test_input_tree_freeze_rolls_back_partial_permission_changes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            item = root / "nested" / "input.json"
            item.parent.mkdir()
            item.write_text("{}\\n", encoding="utf-8")
            original_file_mode = item.stat().st_mode & 0o777
            original_directory_mode = item.parent.stat().st_mode & 0o777
            real_chmod = os.chmod
            calls = 0

            def fail_once(path: str | os.PathLike[str], mode: int) -> None:
                nonlocal calls
                calls += 1
                if calls == 2:
                    raise OSError("synthetic permission failure")
                real_chmod(path, mode)

            with patch.object(qualification.os, "chmod", side_effect=fail_once):
                result = qualification.make_input_tree_read_only(root, ("nested/input.json",))
            self.assertIsNone(result)
            self.assertEqual(item.stat().st_mode & 0o777, original_file_mode)
            self.assertEqual(item.parent.stat().st_mode & 0o777, original_directory_mode)

    def test_input_freeze_raises_when_partial_rollback_fails(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            item = root / "nested" / "input.json"
            item.parent.mkdir()
            item.write_text("{}\\n", encoding="utf-8")
            real_chmod = os.chmod
            calls = 0

            def fail_freeze_and_first_restore(path: str | os.PathLike[str], mode: int) -> None:
                nonlocal calls
                calls += 1
                if calls in (2, 3):
                    raise OSError("synthetic permission failure")
                real_chmod(path, mode)

            with patch.object(qualification.os, "chmod", side_effect=fail_freeze_and_first_restore):
                with self.assertRaises(qualification.InputFreezeError):
                    qualification.make_input_tree_read_only(root, ("nested/input.json",))

    def test_source_tree_clean_detects_tracked_and_untracked_source_changes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tracked = root / "tools" / "tracked.py"
            tracked.parent.mkdir()
            tracked.write_text("VALUE = 1\\n", encoding="utf-8")
            gitignore = root / ".gitignore"
            gitignore.write_text("ignored-source.py\n", encoding="utf-8")
            commands = (
                ["git", "init", "-q"],
                ["git", "config", "user.email", "qualification-test@example.invalid"],
                ["git", "config", "user.name", "Qualification Test"],
                ["git", "add", ".gitignore", "tools/tracked.py"],
                ["git", "commit", "-q", "-m", "synthetic fixture"],
            )
            for command in commands:
                subprocess.run(
                    command, cwd=root, check=True,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            self.assertTrue(qualification.source_tree_clean(root))
            tracked.write_text("VALUE = 2\\n", encoding="utf-8")
            self.assertFalse(qualification.source_tree_clean(root))
            tracked.write_text("VALUE = 1\\n", encoding="utf-8")
            self.assertTrue(qualification.source_tree_clean(root))
            subprocess.run(
                ["git", "update-index", "--assume-unchanged", "tools/tracked.py"],
                cwd=root, check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            self.assertFalse(qualification.source_tree_clean(root))
            subprocess.run(
                ["git", "update-index", "--no-assume-unchanged", "tools/tracked.py"],
                cwd=root, check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            self.assertTrue(qualification.source_tree_clean(root))
            subprocess.run(
                ["git", "update-index", "--skip-worktree", "tools/tracked.py"],
                cwd=root, check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            self.assertFalse(qualification.source_tree_clean(root))
            subprocess.run(
                ["git", "update-index", "--no-skip-worktree", "tools/tracked.py"],
                cwd=root, check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            self.assertTrue(qualification.source_tree_clean(root))
            untracked = root / "tests" / "injected.py"
            untracked.parent.mkdir()
            untracked.write_text("VALUE = 3\\n", encoding="utf-8")
            self.assertFalse(qualification.source_tree_clean(root))
            untracked.unlink()
            root_untracked = root / "unexpected.py"
            root_untracked.write_text("VALUE = 4\\n", encoding="utf-8")
            self.assertFalse(qualification.source_tree_clean(root))
            root_untracked.unlink()
            ignored = root / "ignored-source.py"
            ignored.write_text("VALUE = 5\\n", encoding="utf-8")
            subprocess.run(
                ["git", "check-ignore", "-q", "ignored-source.py"],
                cwd=root, check=True,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            self.assertFalse(qualification.source_tree_clean(root))
            ignored.unlink()
            report = root / "artifacts" / "qualification-report.json"
            report.parent.mkdir()
            report.write_text("{}\\n", encoding="utf-8")
            self.assertTrue(
                qualification.source_tree_clean(root, ("artifacts/qualification-report.json",))
            )
            report.write_text('{"extra":true}\\n', encoding="utf-8")
            self.assertFalse(qualification.source_tree_clean(root, ()))

    def test_child_integrity_fence_rejects_head_change(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "fixture.json"
            fixture.write_text("{}\\n", encoding="utf-8")
            hashes = qualification.input_hashes(root, ("fixture.json",))
            with (
                patch.object(qualification, "checked_out_sha", return_value="b" * 40),
                patch.object(qualification, "source_tree_clean", return_value=True),
            ):
                self.assertEqual(
                    qualification.child_execution_integrity_errors(
                        root, "a" * 40, hashes
                    ),
                    ["REVISION_MISMATCH"],
                )

    def test_input_manifest_fence_detects_changed_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = root / "fixture.json"
            fixture.write_bytes(b'{"frozen":true}\\n')
            baseline = qualification.input_hashes(root, ("fixture.json",))
            self.assertTrue(qualification.input_manifest_unchanged(root, baseline))
            fixture.write_bytes(b'{"frozen":false}\\n')
            self.assertFalse(qualification.input_manifest_unchanged(root, baseline))

    def test_dirty_worktree_blocks_all_child_checks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in qualification.INPUT_PATHS:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"baseline input\\n")
            report_path = root / "artifacts" / "qualification-report.json"
            old_cwd = Path.cwd()
            try:
                with (
                    patch.object(qualification, "ROOT", root),
                    patch.object(qualification, "checked_out_sha", return_value="a" * 40),
                    patch.object(qualification, "source_tree_clean", return_value=False),
                    patch.object(qualification.platform, "python_version", return_value="3.13.7"),
                    patch.object(
                        qualification,
                        "dependency_version",
                        side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                    ),
                    patch.dict(os.environ, {"GITHUB_SHA": "a" * 40}),
                    patch.object(qualification, "run_validator") as run_validator,
                    patch.object(qualification, "run_test_suite") as run_test_suite,
                ):
                    return_code = qualification.main(["--report", str(report_path)])
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    self.assertEqual(return_code, 1)
                    self.assertEqual(report["blocker_codes"], ["SOURCE_TREE_DIRTY"])
                    run_validator.assert_not_called()
                    run_test_suite.assert_not_called()
                    self.assertTrue(all(
                        validator["state"] == "blocked_source_integrity"
                        for validator in report["validators"].values()
                    ))
            finally:
                os.chdir(old_cwd)

    def test_runtime_implementation_and_platform_mismatch_block_child_checks(self) -> None:
        scenarios = (
            ("python_implementation", "PyPy", "Linux",
             "PYTHON_IMPLEMENTATION_MISMATCH"),
            ("platform_system", "CPython", "Darwin",
             "PLATFORM_SYSTEM_MISMATCH"),
        )
        for scenario, implementation, system, blocker in scenarios:
            with self.subTest(scenario=scenario), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                for relative in qualification.INPUT_PATHS:
                    path = root / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(b"synthetic input\n")
                report_path = root / "artifacts" / "qualification-report.json"
                old_cwd = Path.cwd()
                try:
                    with (
                        patch.object(qualification, "ROOT", root),
                        patch.object(qualification, "checked_out_sha", return_value="a" * 40),
                        patch.object(qualification, "source_tree_clean", return_value=True),
                        patch.object(qualification.platform, "python_version", return_value="3.13.7"),
                        patch.object(qualification.platform, "python_implementation", return_value=implementation),
                        patch.object(qualification.platform, "system", return_value=system),
                        patch.object(qualification.platform, "machine", return_value="x86_64"),
                        patch.object(
                            qualification,
                            "dependency_version",
                            side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                        ),
                        patch.dict(os.environ, {"GITHUB_SHA": "a" * 40}),
                        patch.object(qualification, "run_validator") as run_validator,
                        patch.object(qualification, "run_test_suite") as run_test_suite,
                    ):
                        return_code = qualification.main(["--report", str(report_path)])
                        report = json.loads(report_path.read_text(encoding="utf-8"))
                        self.assertEqual(return_code, 1)
                        self.assertEqual(report["blocker_codes"], [blocker])
                        self.assertFalse(report["source_integrity"]["preflight_execution_gate_passed"])
                        self.assertFalse(report["source_integrity"]["execution_integrity_preserved"])
                        run_validator.assert_not_called()
                        run_test_suite.assert_not_called()
                        self.assertTrue(all(
                            item["state"] == "blocked_runtime_environment"
                            for item in report["validators"].values()
                        ))
                        self.assertTrue(all(
                            item["state"] == "blocked_runtime_environment"
                            for item in report["test_suites"]
                        ))
                finally:
                    os.chdir(old_cwd)

    def test_runtime_version_mismatch_blocks_all_child_checks(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in qualification.INPUT_PATHS:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"synthetic input\n")
            report_path = root / "artifacts" / "qualification-report.json"
            old_cwd = Path.cwd()
            try:
                with (
                    patch.object(qualification, "ROOT", root),
                    patch.object(qualification, "checked_out_sha", return_value="a" * 40),
                    patch.object(qualification, "source_tree_clean", return_value=True),
                    patch.object(qualification.platform, "python_version", return_value="3.13.8"),
                    patch.object(
                        qualification,
                        "dependency_version",
                        side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                    ),
                    patch.dict(os.environ, {"GITHUB_SHA": "a" * 40}),
                    patch.object(qualification, "run_validator") as run_validator,
                    patch.object(qualification, "run_test_suite") as run_test_suite,
                ):
                    return_code = qualification.main(["--report", str(report_path)])
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    self.assertEqual(return_code, 1)
                    self.assertEqual(report["blocker_codes"], ["PYTHON_VERSION_MISMATCH"])
                    self.assertFalse(report["source_integrity"]["preflight_execution_gate_passed"])
                    self.assertFalse(report["source_integrity"]["execution_integrity_preserved"])
                    run_validator.assert_not_called()
                    run_test_suite.assert_not_called()
                    self.assertTrue(all(
                        item["state"] == "blocked_runtime_environment"
                        for item in report["validators"].values()
                    ))
                    self.assertTrue(all(
                        item["state"] == "blocked_runtime_environment"
                        for item in report["test_suites"]
                    ))
            finally:
                os.chdir(old_cwd)

    def test_final_fence_detects_source_drift_during_permission_restoration(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in qualification.INPUT_PATHS:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"baseline input\\n")
            readme = root / "README.md"
            readme.write_text("baseline documentation\\n", encoding="utf-8")
            for command in (
                ["git", "init", "-q"],
                ["git", "config", "user.email", "qualification-test@example.invalid"],
                ["git", "config", "user.name", "Qualification Test"],
                ["git", "add", "."],
                ["git", "commit", "-q", "-m", "clean qualification fixture"],
            ):
                subprocess.run(
                    command, cwd=root, check=True,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
            expected_head = qualification.checked_out_sha(root)
            self.assertIsNotNone(expected_head)
            report_path = root / "artifacts" / "qualification-report.json"
            old_cwd = Path.cwd()
            real_restore = qualification.restore_input_tree_permissions

            def restore_then_mutate(
                restore_root: Path,
                modes: dict[str, tuple[int, bool]],
            ) -> bool:
                restored = real_restore(restore_root, modes)
                readme.write_text("changed documentation\\n", encoding="utf-8")
                return restored

            def passed_validator(_root: Path, relative_script: str) -> dict[str, object]:
                return {
                    "script": relative_script,
                    "return_code": 0,
                    "timed_out": False,
                    "state": "passed",
                }

            def passed_suite(_root: Path, pattern: str) -> tuple[dict[str, object], bool]:
                return ({
                    "pattern": pattern,
                    "state": "passed",
                    "tests_run": 1,
                    "failures": 0,
                    "errors": 0,
                    "skipped": 0,
                    "expected_failures": 0,
                    "unexpected_successes": 0,
                    "discovery_errors": 0,
                    "worker_exit_code": 0,
                }, False)

            try:
                with (
                    patch.object(qualification, "ROOT", root),
                    patch.object(qualification.platform, "python_version", return_value="3.13.7"),
                    patch.object(
                        qualification,
                        "dependency_version",
                        side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                    ),
                    patch.dict(os.environ, {"GITHUB_SHA": expected_head or ""}),
                    patch.object(qualification, "run_validator", side_effect=passed_validator),
                    patch.object(qualification, "run_test_suite", side_effect=passed_suite),
                    patch.object(
                        qualification,
                        "restore_input_tree_permissions",
                        side_effect=restore_then_mutate,
                    ),
                ):
                    return_code = qualification.main(["--report", str(report_path)])
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    self.assertEqual(return_code, 1)
                    self.assertEqual(report["blocker_codes"], ["SOURCE_TREE_DIRTY"])
                    self.assertTrue(report["source_integrity"]["original_permissions_restored"])
                    self.assertFalse(report["source_integrity"]["execution_integrity_preserved"])
            finally:
                os.chdir(old_cwd)

    def test_unmanifested_source_drift_invalidates_child_result(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in qualification.INPUT_PATHS:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"baseline input\\n")
            unrelated_source = root / "README.md"
            unrelated_source.write_text("baseline documentation\\n", encoding="utf-8")
            report_path = root / "artifacts" / "qualification-report.json"
            old_cwd = Path.cwd()

            def successful_validator(_root: Path, relative_script: str) -> dict[str, object]:
                unrelated_source.write_text("changed documentation\\n", encoding="utf-8")
                return {
                    "script": relative_script,
                    "return_code": 0,
                    "timed_out": False,
                    "state": "passed",
                }

            try:
                with (
                    patch.object(qualification, "ROOT", root),
                    patch.object(qualification, "checked_out_sha", return_value="a" * 40),
                    patch.object(qualification, "source_tree_clean", side_effect=[True, False, False]),
                    patch.object(qualification.platform, "python_version", return_value="3.13.7"),
                    patch.object(
                        qualification,
                        "dependency_version",
                        side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                    ),
                    patch.dict(os.environ, {"GITHUB_SHA": "a" * 40}),
                    patch.object(qualification, "run_validator", side_effect=successful_validator) as run_validator,
                    patch.object(qualification, "run_test_suite") as run_test_suite,
                ):
                    return_code = qualification.main(["--report", str(report_path)])
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    self.assertEqual(return_code, 1)
                    self.assertEqual(report["blocker_codes"], ["SOURCE_TREE_DIRTY"])
                    self.assertEqual(run_validator.call_count, 1)
                    run_test_suite.assert_not_called()
                    self.assertEqual(
                        report["validators"]["endpoint_profile"]["state"],
                        "execution_integrity_lost",
                    )
                    self.assertFalse(
                        report["source_integrity"]["execution_integrity_preserved"]
                    )
                    self.assertTrue(all(
                        validator["state"] == "blocked_execution_integrity_lost"
                        for name, validator in report["validators"].items()
                        if name != "endpoint_profile"
                    ))
            finally:
                os.chdir(old_cwd)

    def test_manifest_drift_stops_later_checks_and_discards_current_result(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in qualification.INPUT_PATHS:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"baseline input\\n")
            report_path = root / "artifacts" / "qualification-report.json"
            changed_path = root / qualification.INPUT_PATHS[0]
            old_cwd = Path.cwd()

            def mutating_validator(_root: Path, relative_script: str) -> dict[str, object]:
                # Simulate a child bypassing ordinary read-only mode bits.
                os.chmod(changed_path, 0o644)
                changed_path.write_bytes(b"mutated input\\n")
                return {
                    "script": relative_script,
                    "return_code": 0,
                    "timed_out": False,
                    "state": "passed",
                }

            try:
                with (
                    patch.object(qualification, "ROOT", root),
                    patch.object(qualification, "checked_out_sha", return_value="a" * 40),
                    patch.object(qualification, "source_tree_clean", return_value=True),
                    patch.object(qualification.platform, "python_version", return_value="3.13.7"),
                    patch.object(
                        qualification,
                        "dependency_version",
                        side_effect={"jsonschema": "4.26.0", "cryptography": "50.0.2"}.get,
                    ),
                    patch.dict(os.environ, {"GITHUB_SHA": "a" * 40}),
                    patch.object(qualification, "run_validator", side_effect=mutating_validator) as run_validator,
                    patch.object(qualification, "run_test_suite") as run_test_suite,
                ):
                    return_code = qualification.main(["--report", str(report_path)])
                    report = json.loads(report_path.read_text(encoding="utf-8"))
                    self.assertEqual(return_code, 1)
                    self.assertEqual(run_validator.call_count, 1)
                    run_test_suite.assert_not_called()
                    self.assertEqual(report["status"], "failed")
                    self.assertEqual(report["blocker_codes"], ["INPUT_DIGEST_CHANGED"])
                    self.assertEqual(
                        report["validators"]["endpoint_profile"]["state"],
                        "input_drift_detected",
                    )
                    self.assertTrue(all(
                        report["validators"][name]["state"] == "blocked_execution_integrity_lost"
                        for name in ("endpoint_approval_binding", "capability_registry", "mutation_receipt")
                    ))
                    self.assertTrue(all(
                        suite["state"] == "blocked_execution_integrity_lost"
                        for suite in report["test_suites"]
                    ))
            finally:
                os.chdir(old_cwd)

    def test_manifest_hashing_rejects_symlinked_files_and_parents(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            actual_dir = root / "actual"
            actual_dir.mkdir()
            actual = actual_dir / "input.json"
            actual.write_text("{}\\n", encoding="utf-8")
            (root / "linked-file.json").symlink_to(actual)
            (root / "linked-dir").symlink_to(actual_dir, target_is_directory=True)

            self.assertEqual(
                qualification.input_hashes(root, ("linked-file.json",)),
                {"linked-file.json": None},
            )
            self.assertEqual(
                qualification.input_hashes(root, ("linked-dir/input.json",)),
                {"linked-dir/input.json": None},
            )

    def test_manifest_hashing_rejects_path_traversal(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            root = parent / "root"
            root.mkdir()
            outside = parent / "outside-qualification-input.json"
            outside.write_text("not part of the manifest\\n", encoding="utf-8")
            self.assertEqual(
                qualification.input_hashes(root, ("../outside-qualification-input.json",)),
                {"../outside-qualification-input.json": None},
            )

    def test_missing_input_is_explicit_not_silently_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            actual = qualification.input_hashes(Path(directory), ("missing.json",))
            self.assertEqual(actual, {"missing.json": None})

    def test_child_environment_does_not_forward_token_or_home_values(self) -> None:
        child = qualification.child_environment({
            "PATH": "/usr/bin",
            "HOME": "/private/home",
            "GITHUB_TOKEN": "do-not-forward",
            "VENDOR_API_TOKEN": "do-not-forward",
            "AWS_SECRET_ACCESS_KEY": "do-not-forward",
        })
        self.assertEqual(child.get("PATH"), "/usr/bin")
        self.assertNotIn("HOME", child)
        self.assertNotIn("GITHUB_TOKEN", child)
        self.assertNotIn("VENDOR_API_TOKEN", child)
        self.assertNotIn("AWS_SECRET_ACCESS_KEY", child)
        self.assertEqual(child.get("PYTHONNOUSERSITE"), "1")

    def test_suite_success_requires_one_or_more_executed_tests(self) -> None:
        self.assertFalse(qualification.successful_suite({
            "pattern": "test_vendor_endpoint_qualification_runner.py", "state": "passed", "tests_run": 0, "failures": 0, "errors": 0,
            "skipped": 0, "expected_failures": 0, "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }))

    def test_suite_success_rejects_boolean_test_counts(self) -> None:
        # bool is a subclass of int in Python; JSON true must not count as 1 test.
        self.assertFalse(qualification.successful_suite({
            "pattern": "test_vendor_endpoint_qualification_runner.py", "state": "passed", "tests_run": True, "failures": 0, "errors": 0,
            "skipped": 0, "expected_failures": 0, "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }))
        self.assertFalse(qualification.successful_suite({
            "pattern": "test_vendor_endpoint_qualification_runner.py", "state": "passed", "tests_run": 1, "failures": False, "errors": 0,
            "skipped": 0, "expected_failures": 0, "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }))

    def test_suite_success_rejects_unregistered_suite_identity(self) -> None:
        self.assertFalse(qualification.successful_suite({
            "pattern": "unregistered_test_suite.py",
            "state": "passed",
            "tests_run": 1,
            "failures": 0,
            "errors": 0,
            "skipped": 0,
            "expected_failures": 0,
            "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }))

    def test_suite_success_rejects_skips_even_when_test_runner_is_successful(self) -> None:
        self.assertFalse(qualification.successful_suite({
            "pattern": "test_vendor_endpoint_qualification_runner.py", "state": "passed", "tests_run": 1, "failures": 0, "errors": 0,
            "skipped": 1, "expected_failures": 0, "unexpected_successes": 0,
            "discovery_errors": 0,
            "failure_fingerprints": [],
        }))

    def test_worker_summary_contract_accepts_only_clean_pass_evidence(self) -> None:
        summary = self._worker_summary()
        self.assertEqual(
            qualification.worker_summary_errors(
                summary, "test_vendor_endpoint_qualification_runner.py", 0
            ),
            [],
        )

    def test_worker_summary_contract_rejects_open_or_incomplete_schemas(self) -> None:
        extra = self._worker_summary(debug="must not enter evidence")
        missing = self._worker_summary()
        del missing["errors"]
        for summary in (extra, missing):
            with self.subTest(summary=summary):
                self.assertEqual(
                    qualification.worker_summary_errors(
                        summary, "test_vendor_endpoint_qualification_runner.py", 0
                    ),
                    ["SUMMARY_FIELDS_MISMATCH"],
                )

    def test_worker_summary_contract_rejects_boolean_and_negative_counters(self) -> None:
        for value in (True, -1):
            with self.subTest(value=value):
                summary = self._worker_summary(tests_run=value)
                self.assertEqual(
                    qualification.worker_summary_errors(
                        summary, "test_vendor_endpoint_qualification_runner.py", 0
                    ),
                    ["SUMMARY_COUNTER_INVALID"],
                )

    def test_worker_summary_contract_accepts_only_sorted_sha256_failure_fingerprints(self) -> None:
        fingerprint = "a" * 64
        failed = self._worker_summary(
            state="failed",
            failures=1,
            failure_fingerprints=[fingerprint],
        )
        self.assertEqual(
            qualification.worker_summary_errors(
                failed, "test_vendor_endpoint_qualification_runner.py", 1
            ),
            [],
        )
        for malformed in (
            ["A" * 64],
            ["a" * 63],
            ["x" * 64],
            [fingerprint, fingerprint],
            ["b" * 64, "a" * 64],
        ):
            with self.subTest(malformed=malformed):
                candidate = self._worker_summary(
                    state="failed",
                    failures=1,
                    failure_fingerprints=malformed,
                )
                self.assertEqual(
                    qualification.worker_summary_errors(
                        candidate, "test_vendor_endpoint_qualification_runner.py", 1
                    ),
                    ["FAILURE_FINGERPRINTS_INVALID"],
                )

    def test_worker_summary_fingerprint_count_matches_test_failures(self) -> None:
        candidate = self._worker_summary(
            state="failed",
            failures=1,
            failure_fingerprints=[],
        )
        self.assertEqual(
            qualification.worker_summary_errors(
                candidate, "test_vendor_endpoint_qualification_runner.py", 1
            ),
            ["FAILURE_FINGERPRINT_COUNT_MISMATCH"],
        )

    def test_worker_summary_contract_rejects_state_exit_mismatch(self) -> None:
        self.assertEqual(
            qualification.worker_summary_errors(
                self._worker_summary(), "test_vendor_endpoint_qualification_runner.py", 1
            ),
            ["PASSED_SUMMARY_EXIT_MISMATCH"],
        )
        self.assertEqual(
            qualification.worker_summary_errors(
                self._worker_summary(state="failed"), "test_vendor_endpoint_qualification_runner.py", 0
            ),
            ["FAILED_SUMMARY_EXIT_MISMATCH"],
        )

    def test_worker_summary_contract_requires_failure_evidence_for_failed_state(self) -> None:
        self.assertEqual(
            qualification.worker_summary_errors(
                self._worker_summary(state="failed"),
                "test_vendor_endpoint_qualification_runner.py",
                1,
            ),
            ["FAILED_SUMMARY_HAS_NO_FAILURE_EVIDENCE"],
        )
        self.assertEqual(
            qualification.worker_summary_errors(
                self._worker_summary(
                    state="failed",
                    errors=1,
                    failure_fingerprints=["b" * 64],
                ),
                "test_vendor_endpoint_qualification_runner.py",
                1,
            ),
            [],
        )

    def test_worker_summary_contract_fixes_runner_error_shape(self) -> None:
        runner_error = self._worker_summary(
            state="runner_error",
            tests_run=0,
            errors=1,
            discovery_errors=1,
        )
        self.assertEqual(
            qualification.worker_summary_errors(
                runner_error, "test_vendor_endpoint_qualification_runner.py", 2
            ),
            [],
        )
        runner_error["discovery_errors"] = 0
        self.assertEqual(
            qualification.worker_summary_errors(
                runner_error, "test_vendor_endpoint_qualification_runner.py", 2
            ),
            ["RUNNER_ERROR_SUMMARY_INCONSISTENT"],
        )

    def test_worker_summary_contract_binds_the_requested_suite_identity(self) -> None:
        self.assertEqual(
            qualification.worker_summary_errors(
                self._worker_summary(),
                "test_vendor_operation_receipt.py",
                0,
            ),
            ["SUMMARY_PATTERN_MISMATCH"],
        )

    def test_clean_evidence_is_the_only_pass_state(self) -> None:
        self.assertEqual(qualification.qualification_status([]), "passed")

    def test_unavailable_evidence_is_incomplete_not_pass(self) -> None:
        self.assertEqual(
            qualification.qualification_status(["COMMIT_SHA_UNAVAILABLE"]),
            "incomplete",
        )

    def test_failed_validator_is_never_downgraded_to_incomplete(self) -> None:
        self.assertEqual(
            qualification.qualification_status(["PROFILE_VALIDATOR_FAILED"]),
            "failed",
        )

    def test_failed_receipt_validator_is_never_downgraded_to_incomplete(self) -> None:
        self.assertEqual(
            qualification.qualification_status(["RECEIPT_VALIDATOR_FAILED"]),
            "failed",
        )


if __name__ == "__main__":
    unittest.main()
