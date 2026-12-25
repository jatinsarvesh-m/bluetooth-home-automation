from src.controller import HomeController
from src.communication import CommunicationChannel
from src.protocol import build_command_packet


def test_successful_transmission_updates_statistics():
    controller = HomeController()
    controller.connect()
    controller.authenticate("2468")
    channel = CommunicationChannel()
    packet = build_command_packet("0001", "LIGHT", "ON")
    response, status, elapsed = channel.transmit(controller, packet, 20, 100)
    assert status == "SUCCESS"
    assert response.startswith("@ACK|")
    assert elapsed == 20
    assert channel.stats["ack"] == 1


def test_timeout_does_not_execute_command():
    controller = HomeController()
    controller.connect()
    controller.authenticate("2468")
    channel = CommunicationChannel()
    packet = build_command_packet("0001", "LIGHT", "ON")
    response, status, _ = channel.transmit(controller, packet, 200, 100)
    assert status == "TIMEOUT"
    assert response.startswith("@NACK|0001|TIMEOUT|")
    assert controller.devices["LIGHT"]["on"] is False
    assert channel.stats["timeouts"] == 1
