"""Trusted resource-control worker; it contains no candidate-loading path."""

from __future__ import annotations

import ctypes
import json
import subprocess
import sys
import time


def main() -> int:
    mode = sys.argv[1]
    line = sys.stdin.buffer.readline()
    if not line:
        raise RuntimeError("missing worker request")
    request = json.loads(line.decode("utf-8-sig"))
    if request != {"mode": mode}:
        raise RuntimeError("worker mode mismatch")
    if mode == "timeout_tree":
        child = subprocess.Popen([sys.executable, "-S", "-c", "import time; time.sleep(120)"])
        in_any_job = ctypes.c_int()
        is_process_in_job = ctypes.windll.kernel32.IsProcessInJob
        is_process_in_job.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_int)]
        is_process_in_job.restype = ctypes.c_int
        membership_query_succeeded = bool(
            is_process_in_job(int(child._handle), None, ctypes.byref(in_any_job))
        )
        print(
            json.dumps(
                {
                    "child_pid": child.pid,
                    "started": True,
                    "child_is_in_job": membership_query_succeeded and bool(in_any_job.value),
                }
            ),
            flush=True,
        )
        time.sleep(120)
        return 0
    if mode == "breakaway_probe":
        try:
            child = subprocess.Popen(
                [sys.executable, "-S", "-c", "pass"],
                creationflags=0x01000000,
            )
        except OSError as exc:
            print(json.dumps({"breakaway_blocked": True, "error": type(exc).__name__}))
            return 0
        child.wait(timeout=5)
        print(json.dumps({"breakaway_blocked": False, "child_exit_code": child.returncode}))
        return 0
    if mode == "cpu_busy":
        while True:
            pass
    if mode == "memory_growth":
        blocks: list[bytearray] = []
        allocated_bytes = 0
        attempted_bytes = 0
        block_bytes = 1024 * 1024
        try:
            for _ in range(512):
                attempted_bytes = allocated_bytes + block_bytes
                block = bytearray(block_bytes)
                for offset in range(0, len(block), 4096):
                    block[offset] = 1
                blocks.append(block)
                allocated_bytes += block_bytes
        except MemoryError:
            print(
                json.dumps(
                    {
                        "allocation_blocked": True,
                        "failure_kind": "MemoryError",
                        "highest_successful_allocation_bytes": allocated_bytes,
                        "failed_allocation_size_bytes": block_bytes,
                        "attempted_total_bytes": attempted_bytes,
                        "allocation_unit_bytes": block_bytes,
                    }
                )
            )
            return 0
        print(
            json.dumps(
                {
                    "allocation_blocked": False,
                    "failure_kind": None,
                    "highest_successful_allocation_bytes": allocated_bytes,
                    "failed_allocation_size_bytes": None,
                    "attempted_total_bytes": attempted_bytes,
                    "allocation_unit_bytes": block_bytes,
                }
            )
        )
        return 0
    raise RuntimeError(f"unknown fixture mode: {mode}")


if __name__ == "__main__":
    raise SystemExit(main())