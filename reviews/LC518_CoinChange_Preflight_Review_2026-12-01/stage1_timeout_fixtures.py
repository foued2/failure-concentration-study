"""Zero-network timeout/protocol-error fixtures for both Stage 1 request functions."""

from __future__ import annotations

import http.client
import json
import socket
from unittest.mock import patch

import dummy_api_probe
import stage1_collect


CASES = (
    ("TimeoutError", lambda: TimeoutError("fixture timeout")),
    ("socket.timeout", lambda: socket.timeout("fixture socket timeout")),
    ("http.client.HTTPException", lambda: http.client.HTTPException("fixture protocol error")),
)


def run_self_tests() -> dict:
    tested = []
    mocked_calls = 0
    for module, label, request_function in (
        (dummy_api_probe, "dummy_api_probe.request_once", dummy_api_probe.request_once),
        (stage1_collect, "stage1_collect.request_once", stage1_collect.request_once),
    ):
        for case_name, exception_factory in CASES:
            exception = exception_factory()
            with patch.object(
                module.urllib.request, "urlopen", side_effect=exception
            ) as mocked_urlopen:
                status, raw_body, transport_error = request_function(
                    b'{"fixture":true}', "dummy-key-not-used"
                )
            mocked_calls += mocked_urlopen.call_count
            assert status is None, (label, case_name, status)
            assert raw_body == b"", (label, case_name, raw_body)
            assert isinstance(transport_error, str) and transport_error.startswith(
                f"{type(exception).__name__}:"
            ), (label, case_name, transport_error)
            assert mocked_urlopen.call_count == 1
            tested.append({"function": label, "case": case_name, "result": "STRUCTURED"})
    assert mocked_calls == len(CASES) * 2
    return {
        "status": "PASS",
        "network_requests": 0,
        "mocked_urlopen_invocations": mocked_calls,
        "cases": tested,
    }


if __name__ == "__main__":
    print(json.dumps(run_self_tests(), indent=2))
