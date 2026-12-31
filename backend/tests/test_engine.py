from datetime import UTC, datetime

import pytest

from app.engine.normalizer import NORMALIZERS, normalize
from app.engine.severity import classify
from app.models.LogEvent import Severity, SourceType


def test_auth_login_failure_normalize_and_classify() -> None:
    ts = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    raw = {
        "timestamp": ts,
        "source_type": SourceType.AUTH,
        "source_ip": "10.0.0.5",
        "dest_ip": "10.0.0.1",
        "source_port": 54321,
        "dest_port": 22,
        "event_type": "login_failure",
        "hostname": "ssh-01",
        "username": "alice",
        "auth_method": "password",
        "result": "failure",
        "failure_reason": "invalid_password",
        "service": "sshd",
    }

    event = normalize(raw)

    assert event["timestamp"] == ts
    assert event["source_type"] == SourceType.AUTH
    assert event["source_ip"] == "10.0.0.5"
    assert event["dest_port"] == 22
    assert event["event_type"] == "login_failure"
    assert event["hostname"] == "ssh-01"
    assert event["username"] == "alice"
    assert event["raw"] is raw
    assert event["normalized"] == {
        "auth_method": "password",
        "result": "failure",
        "failure_reason": "invalid_password",
        "service": "sshd",
    }
    assert classify(event) == Severity.MEDIUM


def test_unknown_source_falls_back_to_generic_and_info() -> None:
    raw = {
        "source_type": "custom_appliance",
        "message": "heartbeat ok",
    }

    event = normalize(raw)

    assert event["source_type"] == "custom_appliance"
    assert isinstance(event["timestamp"], datetime)
    assert event["raw"] is raw
    assert event["normalized"] == {"message": "heartbeat ok"}
    assert classify(event) == Severity.INFO


def test_missing_source_defaults_to_generic() -> None:
    event = normalize({"message": "untyped log line"})

    assert event["source_type"] == SourceType.GENERIC
    assert event["normalized"] == {"message": "untyped log line"}
    assert classify(event) == Severity.INFO


def test_firewall_specific_fields() -> None:
    event = normalize(
        {
            "source_type": "firewall",
            "event_type": "firewall_deny",
            "action": "deny",
            "protocol": "TCP",
            "bytes_sent": 120,
            "bytes_received": 0,
            "rule_name": "block-ssh",
        }
    )

    assert event["normalized"] == {
        "action": "deny",
        "protocol": "TCP",
        "bytes_sent": 120,
        "bytes_received": 0,
        "rule_name": "block-ssh",
    }
    assert classify(event) == Severity.MEDIUM


def test_all_source_types_are_registered() -> None:
    assert set(NORMALIZERS) == {s.value for s in SourceType}


@pytest.mark.parametrize(
    ("event", "expected"),
    [
        # Fixed event-type shortcuts
        ({"event_type": "reverse_shell"}, Severity.HIGH),
        ({"event_type": "login_failure"}, Severity.MEDIUM),
        # Regex tiers via searchable fields
        ({"normalized": {"message": "ransomware encrypted files"}}, Severity.CRITICAL),
        ({"normalized": {"command_line": "detected malware drop"}}, Severity.HIGH),
        ({"normalized": {"signature_name": "ET SCAN port scan"}}, Severity.MEDIUM),
        ({"normalized": {"message": "policy violation noted"}}, Severity.LOW),
        ({"normalized": {"message": "routine health check"}}, Severity.INFO),
    ],
)
def test_classify_severity_tiers(event: dict, expected: Severity) -> None:
    assert classify(event) == expected