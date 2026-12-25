"""Packet construction and validation for the simulated home controller."""

from dataclasses import dataclass
import re

HEADER = "@CMD"
VALID_DEVICES = {"LIGHT", "FAN", "AC"}
VALID_ACTIONS = {"ON", "OFF"}
COMMAND_ID_PATTERN = re.compile(r"^[0-9]{4}$")


class ProtocolError(ValueError):
    """Raised when a command packet is malformed or invalid."""

    def __init__(self, code: str, message: str, command_id: str = "0000"):
        super().__init__(message)
        self.code = code
        self.command_id = command_id


@dataclass(frozen=True)
class CommandPacket:
    command_id: str
    device_id: str
    action: str


def calculate_checksum(payload: str) -> str:
    """Return an 8-bit XOR checksum as two uppercase hexadecimal characters."""
    value = 0
    for byte in payload.encode("utf-8"):
        value ^= byte
    return f"{value:02X}"


def build_command_packet(command_id: str, device_id: str, action: str) -> str:
    command_id = str(command_id).strip()
    device_id = str(device_id).strip().upper()
    action = str(action).strip().upper()

    if not COMMAND_ID_PATTERN.fullmatch(command_id):
        raise ValueError("Command ID must contain exactly four digits.")
    if device_id not in VALID_DEVICES:
        raise ValueError(f"Unsupported device ID: {device_id}")
    if action not in VALID_ACTIONS:
        raise ValueError(f"Unsupported action: {action}")

    payload = f"CMD|{command_id}|{device_id}|{action}"
    return f"{HEADER}|{command_id}|{device_id}|{action}|{calculate_checksum(payload)}"


def decode_command_packet(packet: str) -> CommandPacket:
    if not isinstance(packet, str):
        raise ProtocolError("INVALID_FORMAT", "Packet must be text.")

    fields = packet.strip().split("|")
    if len(fields) != 5 or fields[0] != HEADER:
        raise ProtocolError("INVALID_FORMAT", "Expected @CMD|ID|DEVICE|ACTION|CHECKSUM.")

    _, command_id, device_id, action, supplied_checksum = fields
    if not COMMAND_ID_PATTERN.fullmatch(command_id):
        raise ProtocolError("INVALID_COMMAND_ID", "Command ID must contain four digits.")

    device_id = device_id.upper()
    action = action.upper()

    payload = f"CMD|{command_id}|{device_id}|{action}"
    expected_checksum = calculate_checksum(payload)
    if supplied_checksum.upper() != expected_checksum:
        raise ProtocolError(
            "INVALID_CHECKSUM",
            "Packet checksum does not match.",
            command_id,
        )

    if device_id not in VALID_DEVICES:
        raise ProtocolError(
            "UNKNOWN_DEVICE",
            f"Unknown device ID: {device_id}",
            command_id,
        )

    if action not in VALID_ACTIONS:
        raise ProtocolError(
            "INVALID_ACTION",
            f"Unsupported action: {action}",
            command_id,
        )

    return CommandPacket(command_id, device_id, action)


def encode_response(kind: str, command_id: str, code: str) -> str:
    """Encode ACK/NACK response with the same XOR checksum convention."""
    kind = kind.upper()
    if kind not in {"ACK", "NACK"}:
        raise ValueError("Response kind must be ACK or NACK.")
    if not COMMAND_ID_PATTERN.fullmatch(str(command_id)):
        command_id = "0000"

    code = re.sub(r"[^A-Z0-9_]", "_", str(code).upper())
    payload = f"{kind}|{command_id}|{code}"
    return f"@{kind}|{command_id}|{code}|{calculate_checksum(payload)}"


def extract_command_id(packet: str) -> str | None:
    if not isinstance(packet, str):
        return None
    fields = packet.strip().split("|")
    if len(fields) >= 2 and COMMAND_ID_PATTERN.fullmatch(fields[1]):
        return fields[1]
    return None
