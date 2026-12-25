from src.controller import HomeController
from src.protocol import build_command_packet


def test_authentication_requires_connection():
    controller = HomeController()
    assert controller.authenticate("2468") is False
    assert controller.authenticated is False


def test_valid_packet_switches_device_on():
    controller = HomeController()
    controller.connect()
    assert controller.authenticate("2468")
    packet = build_command_packet("0001", "LIGHT", "ON")
    response, status = controller.process_packet(packet)
    assert status == "SUCCESS"
    assert response.startswith("@ACK|0001|SUCCESS|")
    assert controller.devices["LIGHT"]["on"] is True


def test_packet_is_rejected_without_authentication():
    controller = HomeController()
    controller.connect()
    packet = build_command_packet("0002", "FAN", "ON")
    response, status = controller.process_packet(packet)
    assert status == "DENIED"
    assert response.startswith("@NACK|0002|AUTH_REQUIRED|")


def test_disconnect_blocks_packet():
    controller = HomeController()
    packet = build_command_packet("0003", "AC", "ON")
    response, status = controller.process_packet(packet)
    assert status == "ERROR"
    assert response.startswith("@NACK|0003|DISCONNECTED|")


def test_total_active_power():
    controller = HomeController()
    controller.connect()
    controller.authenticate("2468")
    controller.process_packet(build_command_packet("0001", "LIGHT", "ON"))
    controller.process_packet(build_command_packet("0002", "FAN", "ON"))
    assert controller.total_active_power() == 87
