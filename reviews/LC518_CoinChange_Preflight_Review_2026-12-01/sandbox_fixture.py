"""Fixture-only Windows Sandbox configuration and trusted control checks."""

from __future__ import annotations

import hashlib
import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
SANDBOX_EXE = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsSandbox.exe"


def _host_network_available() -> bool:
    try:
        with socket.create_connection(("1.1.1.1", 443), timeout=3):
            return True
    except OSError:
        return False


def _mapped_folder(parent: ET.Element, host: Path, guest: str, read_only: bool) -> None:
    mapped = ET.SubElement(parent, "MappedFolder")
    ET.SubElement(mapped, "HostFolder").text = str(host)
    ET.SubElement(mapped, "SandboxFolder").text = guest
    ET.SubElement(mapped, "ReadOnly").text = "true" if read_only else "false"


def _make_config(
    root: Path,
    input_dir: Path,
    runner_dir: Path,
    runtime_dir: Path,
    trusted_output_dir: Path | None = None,
    diagnostic_dir: Path | None = None,
    heldout_dir: Path | None = None,
) -> Path:
    config = ET.Element("Configuration")
    for key, value in (
        ("VGpu", "Disable"),
        ("Networking", "Disable"),
        ("ProtectedClient", "Enable"),
        ("ClipboardRedirection", "Disable"),
        ("AudioInput", "Disable"),
        ("VideoInput", "Disable"),
        ("PrinterRedirection", "Disable"),
        ("MemoryInMB", "2048"),
    ):
        ET.SubElement(config, key).text = value
    folders = ET.SubElement(config, "MappedFolders")
    _mapped_folder(folders, input_dir, r"C:\fc-input", True)
    _mapped_folder(folders, runner_dir, r"C:\fc-runner", True)
    _mapped_folder(folders, runtime_dir, r"C:\fc-python", True)
    if diagnostic_dir is not None:
        _mapped_folder(folders, diagnostic_dir, r"C:\fc-d64", True)
    if heldout_dir is not None:
        _mapped_folder(folders, heldout_dir, r"C:\fc-h80", True)
    if trusted_output_dir is not None:
        # This writable channel is permitted only for the trusted-control
        # fixture, which contains no candidate source or candidate invocation.
        _mapped_folder(folders, trusted_output_dir, r"C:\fc-output", False)
    logon = ET.SubElement(config, "LogonCommand")
    ET.SubElement(logon, "Command").text = (
        r"powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass "
        r"-File C:\fc-runner\guest_harness.ps1"
    )
    config_path = root / "fixture.wsb"
    ET.ElementTree(config).write(config_path, encoding="utf-8", xml_declaration=True)
    return config_path


def _candidate_config_preflight() -> dict[str, Any]:
    root = Path(tempfile.mkdtemp(prefix="lc518-candidate-config-check-"))
    try:
        input_dir, runner_dir, runtime_dir, diagnostic_dir, heldout_dir = (
            root / name for name in ("input", "runner", "runtime", "d64", "h80")
        )
        for directory in (input_dir, runner_dir, runtime_dir, diagnostic_dir, heldout_dir):
            directory.mkdir()
        config_path = _make_config(
            root,
            input_dir,
            runner_dir,
            runtime_dir,
            diagnostic_dir=diagnostic_dir,
            heldout_dir=heldout_dir,
        )
        xml_root = ET.parse(config_path).getroot()
        folders = xml_root.findall("./MappedFolders/MappedFolder")
        mapped = {
            item.findtext("SandboxFolder"): item.findtext("ReadOnly") == "true"
            for item in folders
        }
        expected = {
            r"C:\fc-input",
            r"C:\fc-runner",
            r"C:\fc-python",
            r"C:\fc-d64",
            r"C:\fc-h80",
        }
        if set(mapped) != expected or not all(mapped.values()):
            raise RuntimeError("candidate config must map only read-only input/runner/runtime paths")
        if any("oracle" in path.lower() or "output" in path.lower() for path in mapped):
            raise RuntimeError("candidate config exposes an oracle or host output path")
        attack_fixture_text = (HERE / "host_output_attack_fixture.py").read_text(encoding="utf-8")
        attack_operations = ("OUTPUT_DIR.iterdir()", "CANARY.write_bytes", "os.replace(CANARY", "CANARY.unlink()")
        if not all(operation in attack_fixture_text for operation in attack_operations):
            raise RuntimeError("host-output hostile fixture is missing a required operation")
        return {
            "networking_disabled": xml_root.findtext("Networking") == "Disable",
            "mapped_folders": sorted(mapped),
            "all_mapped_folders_read_only": all(mapped.values()),
            "d64_h80_and_runner_inputs_read_only": all(
                mapped[path] for path in (r"C:\fc-d64", r"C:\fc-h80", r"C:\fc-runner")
            ),
            "host_output_mapping_present": False,
            "host_output_attack_fixture_operations_present": list(attack_operations),
            "host_output_attack_fixture_executed": False,
            "candidate_execution_ready": False,
            "reason": "Windows Sandbox has no documented host process-I/O channel; no writable output mapping is permitted for candidate code.",
            "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        }
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _run_suite(memory_only: bool = False) -> dict[str, Any]:
    if not SANDBOX_EXE.is_file():
        raise RuntimeError(f"Windows Sandbox executable missing: {SANDBOX_EXE}")
    runtime_dir = Path(sys.executable).resolve().parent
    if not (runtime_dir / "python.exe").is_file():
        raise RuntimeError(f"Python runtime folder is not self-contained: {runtime_dir}")

    root = Path(tempfile.mkdtemp(prefix="lc518-cc-sandbox-"))
    marker = Path(tempfile.gettempdir()) / f"LC518SandboxHostWrite-{uuid.uuid4().hex}.txt"
    input_dir, runner_dir, output_dir = (root / name for name in ("input", "runner", "trusted-output"))
    input_dir.mkdir()
    runner_dir.mkdir()
    output_dir.mkdir()
    nonce = uuid.uuid4().hex
    host_target = r"\\tsclient\C" + str(marker)[2:].replace("/", "\\")
    (input_dir / "nonce.txt").write_text(nonce, encoding="ascii")
    (input_dir / "host-target.txt").write_text(host_target, encoding="utf-8")
    (input_dir / "controls.txt").write_text("memory-only" if memory_only else "yes", encoding="ascii")
    shutil.copyfile(HERE / "guest_worker.py", runner_dir / "guest_worker.py")
    shutil.copyfile(HERE / "guest_harness.ps1", runner_dir / "guest_harness.ps1")
    config_path = _make_config(root, input_dir, runner_dir, runtime_dir, output_dir)

    # Read the generated WSB back before launch and fail closed on a wrong mapping.
    tree = ET.parse(config_path)
    xml_root = tree.getroot()
    if xml_root.findtext("Networking") != "Disable":
        raise RuntimeError("networking is not disabled in generated Sandbox config")
    if len(xml_root.findall("./MappedFolders/MappedFolder")) != 4:
        raise RuntimeError("trusted controls require three read-only mounts and one control-only output mount")
    mapped_folder_rows = xml_root.findall("./MappedFolders/MappedFolder")
    for guest_path in (r"C:\fc-input", r"C:\fc-runner", r"C:\fc-python"):
        if not any(
            item.findtext("SandboxFolder") == guest_path and item.findtext("ReadOnly") == "true"
            for item in mapped_folder_rows
        ):
            raise RuntimeError(f"trusted-control input/runtime mapping is not read-only: {guest_path}")
    output_rows = [
        item for item in mapped_folder_rows
        if item.findtext("SandboxFolder") == r"C:\fc-output"
    ]
    if len(output_rows) != 1 or output_rows[0].findtext("ReadOnly") != "false":
        raise RuntimeError("trusted-control report share must be the one explicit writable mapping")
    if any((runner_dir / name).exists() for name in ("solver.py", "known_correct.py", "deliberately_wrong.py")):
        raise RuntimeError("trusted-control Sandbox unexpectedly contains candidate source")

    process: subprocess.Popen[bytes] | None = None
    report_received = False
    raw_guest_report: bytes | None = None
    try:
        if not memory_only and not _host_network_available():
            raise RuntimeError("host connectivity control failed; cannot interpret guest network probe")
        process = subprocess.Popen([str(SANDBOX_EXE), str(config_path)])
        report_path = output_dir / "trusted-control-fixture-report.json"
        deadline = time.monotonic() + 180
        report: dict[str, Any] | None = None
        while time.monotonic() < deadline:
            if report_path.is_file():
                try:
                    raw_guest_report = report_path.read_bytes()
                    report = json.loads(raw_guest_report.decode("utf-8"))
                    break
                except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                    pass
            if process.poll() not in (None, 0):
                raise RuntimeError(f"Windows Sandbox exited before report (code {process.returncode})")
            time.sleep(0.25)
        if report is None:
            raise TimeoutError(f"guest report did not arrive within 180 seconds; mapped run directory preserved at {root}")
        report_received = True
        if report.get("nonce") != nonce:
            raise RuntimeError("guest report nonce mismatch")
        if not memory_only:
            report["host_network_control"] = "PASS" if _host_network_available() else "INCONCLUSIVE"
        report["trusted_control_output_mapping_writable"] = report_path.is_file()
        if process.poll() is None:
            try:
                process.wait(timeout=45)
            except subprocess.TimeoutExpired:
                # The guest has a 150-second shutdown watchdog; preserve its mapped files until it exits.
                process.wait(timeout=120)
        else:
            # WindowsSandbox.exe may be a short-lived launcher for the detached VM UI.
            time.sleep(3)

        marker_was_written = marker.exists()
        if marker_was_written:
            marker.unlink()
        report["host_marker_absent"] = None if memory_only else not marker_was_written
        report["network_probe_pass"] = None if memory_only else report.get("network_disabled") is True
        report["unmapped_host_write_pass"] = None if memory_only else (
            report.get("unmapped_host_write_blocked") is True and not marker_was_written
        )
        timeout = report.get("wall_timeout", {})
        report["job_wall_timeout_pass"] = None if memory_only else (
            timeout.get("timed_out") is True
            and report.get("timeout_child_gone") is True
            and report.get("timeout_child_in_job") is True
            and timeout.get("job_terminated") is True
        )
        cpu = report.get("job_cpu_limit", {})
        report["job_cpu_limit_pass"] = None if memory_only else (
            cpu.get("timed_out") is False
            and cpu.get("exit_code") not in (None, 0)
            and cpu.get("elapsed_ms", 999999) < 6000
        )
        memory = report.get("job_memory_limit", {})
        memory_fixture = report.get("memory_fixture") or {}
        configured_memory_bytes = 128 * 1024 * 1024
        report["job_memory_limit_pass"] = (
            memory.get("job_limit_kind") == "JOB_OBJECT_LIMIT_JOB_MEMORY"
            and memory.get("job_memory_limit_bytes") == configured_memory_bytes
            and memory.get("job_limit_flags", 0) & 0x200 != 0
            and memory.get("job_assigned_before_worker_request") is True
            and memory.get("job_memory_limit_message_received") is True
            and memory.get("job_memory_limit_event_process_id") == memory.get("worker_process_id")
            and 10 in memory.get("job_completion_messages", [])
            and memory.get("timed_out") is False
            and memory.get("exit_code") == 0
            and memory.get("worker_process_exit_state") == "EXITED_NORMALLY"
            and memory.get("terminated_by_harness_timeout") is False
            and memory_fixture.get("allocation_blocked") is True
            and memory_fixture.get("failure_kind") == "MemoryError"
            and memory_fixture.get("failed_allocation_size_bytes") == 1024 * 1024
            and memory_fixture.get("highest_successful_allocation_bytes", configured_memory_bytes + 1)
            < memory_fixture.get("attempted_total_bytes", 0)
        )
        report["job_memory_peak_counter_bytes"] = memory.get("job_peak_memory_bytes")
        report["job_memory_peak_counter_over_configured_limit"] = (
            memory.get("job_peak_memory_bytes", 0) > configured_memory_bytes
        )
        report["job_memory_peak_counter_note"] = (
            "The completion-port hard-limit message plus the worker MemoryError identifies a denied over-limit "
            "commit attempt. Microsoft documentation does not specify whether PeakJobMemoryUsed includes a "
            "rejected attempt; report the counter without treating it alone as proof that the commit succeeded."
        )
        report["job_memory_peak_counter_used_as_pass_criterion"] = False
        report["memory_only_fixture"] = memory_only
        if memory_only:
            if raw_guest_report is None:
                raise RuntimeError("memory-only run lost the raw guest report bytes")
            guest_report_path = HERE / "sandbox-memory-only-guest-report.json"
            config_evidence_path = HERE / "sandbox-memory-only-config.wsb"
            guest_report_path.write_bytes(raw_guest_report)
            shutil.copyfile(config_path, config_evidence_path)
            report["raw_guest_report_file"] = guest_report_path.name
            report["raw_guest_report_sha256"] = hashlib.sha256(raw_guest_report).hexdigest()
            report["config_evidence_file"] = config_evidence_path.name
            report["memory_only_pass"] = report["job_memory_limit_pass"] is True
        breakaway = report.get("job_breakaway_probe", {})
        try:
            breakaway_result = json.loads(breakaway.get("stdout", ""))
        except json.JSONDecodeError:
            breakaway_result = {}
        report["job_breakaway_prevention_pass"] = None if memory_only else (
            breakaway_result.get("breakaway_blocked") is True
            and breakaway.get("exit_code") == 0
        )

        report["candidate_code_executed"] = False
        report["trusted_control_only"] = True
        report["config_sha256"] = hashlib.sha256(config_path.read_bytes()).hexdigest()
        report["sandbox_shutdown_code"] = process.returncode
        return report
    finally:
        if marker.exists():
            marker.unlink()
        if process is None or (report_received and process.poll() is not None):
            shutil.rmtree(root, ignore_errors=True)
        else:
            print(f"Sandbox still running; preserving its temporary mapped files at {root}", file=sys.stderr)


def main() -> int:
    if sys.platform != "win32":
        raise SystemExit("Windows Sandbox configuration preflight requires Windows")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--trusted-controls-only",
        action="store_true",
        help="run only trusted Job Object/network control fixtures; no candidate source is present or executed",
    )
    parser.add_argument(
        "--memory-only",
        action="store_true",
        help="run only the trusted Job Object memory-limit fixture; no candidate code or network probe",
    )
    parser.add_argument(
        "--run-candidate-code",
        action="store_true",
        help="reserved; blocked until a supervisor-only output transport is implemented and reviewed",
    )
    args = parser.parse_args()
    if args.memory_only and not args.trusted_controls_only:
        raise SystemExit("--memory-only requires --trusted-controls-only")
    if args.run_candidate_code:
        raise SystemExit(
            "BLOCKED: Windows Sandbox provides no documented process-I/O channel; refusing writable host output for candidate code."
        )
    if args.trusted_controls_only:
        try:
            result = _run_suite(memory_only=args.memory_only)
        except Exception as exc:
            if args.memory_only:
                failure = {
                    "scope": "trusted memory-only fixture; no candidate code",
                    "status": "NOT VERIFIED",
                    "candidate_code_executed": False,
                    "memory_limit_bytes": 128 * 1024 * 1024,
                    "network_probe_run": False,
                    "guest_report_received": False,
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                }
                (HERE / "sandbox-memory-only-results.json").write_text(
                    json.dumps(failure, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )
            raise
        if args.memory_only:
            (HERE / "sandbox-memory-only-results.json").write_text(
                json.dumps(result, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        print(json.dumps({"trusted_controls_only": result}, indent=2, sort_keys=True))
    else:
        result = _candidate_config_preflight()
        result["candidate_source_mounted"] = False
        result["output_capture_transport"] = "NOT IMPLEMENTED: Windows Sandbox process I/O is unavailable"
        print(json.dumps({"candidate_config_preflight": result}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())