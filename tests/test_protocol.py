import pytest

from src.protocol import (
    build_command_packet,
    decode_command_packet,
    encode_response,
    ProtocolError,
)


def test_build_and_decode_valid_packet():
    packet = build_command_packet("0001", "LIGHT", "ON")
    decoded = decode_command_packet(packet)
    assert decoded.command_id == "0001"
    assert decoded.device_id == "LIGHT"
    assert decoded.action == "ON"


def test_checksum_corruption_is_rejected():
    packet = build_command_packet("0002", "FAN", "OFF")
    damaged = packet[:-2] + ("00" if packet[-2:] != "00" else "FF")
    with pytest.raises(ProtocolError) as error:
        decode_command_packet(damaged)
    assert error.value.code == "INVALID_CHECKSUM"


def test_invalid_format_is_rejected():
    with pytest.raises(ProtocolError) as error:
        decode_command_packet("LIGHT:ON")
    assert error.value.code == "INVALID_FORMAT"


def test_unsupported_device_is_rejected():
    packet = "@CMD|0003|PUMP|ON|00"
    with pytest.raises(ProtocolError):
        decode_command_packet(packet)


def test_ack_response_has_expected_prefix():
    response = encode_response("ACK", "0004", "SUCCESS")
    assert response.startswith("@ACK|0004|SUCCESS|")
