from copy import deepcopy

from src.protocol import decode_command_packet, encode_response, ProtocolError

DEFAULT_PIN = "2468"

DEFAULT_DEVICES = {
    "LIGHT": {"name": "Living Room Light", "on": False, "power_w": 12},
    "FAN": {"name": "Ceiling Fan", "on": False, "power_w": 75},
    "AC": {"name": "Air Conditioner", "on": False, "power_w": 1200},
}


class HomeController:
    """Virtual embedded controller with authentication and packet processing."""

    def __init__(self, pin=DEFAULT_PIN):
        self.pin = pin
        self.connected = False
        self.authenticated = False
        self.devices = deepcopy(DEFAULT_DEVICES)

    def connect(self):
        self.connected = True
        return True

    def disconnect(self):
        self.connected = False
        self.authenticated = False
        return True

    def authenticate(self, supplied_pin):
        if not self.connected:
            self.authenticated = False
            return False
        self.authenticated = supplied_pin == self.pin
        return self.authenticated

    def execute_command(self, device_id, action):
        """Legacy internal method retained for compatibility and unit testing."""
        if not self.connected:
            return "ERROR", "Controller is disconnected."
        if not self.authenticated:
            return "DENIED", "Authentication required."
        device_id = str(device_id).strip().upper()
        action = str(action).strip().upper()
        if device_id not in self.devices:
            return "ERROR", f"Unknown device: {device_id}"
        if action not in {"ON", "OFF"}:
            return "ERROR", "Action must be ON or OFF."
        self.devices[device_id]["on"] = action == "ON"
        return "SUCCESS", f'{self.devices[device_id]["name"]} switched {action}.'

    def process_packet(self, packet):
        """Validate a protocol packet, apply it, and return an ACK/NACK string."""
        from src.protocol import extract_command_id

        command_id = extract_command_id(packet) or "0000"

        if not self.connected:
            return encode_response("NACK", command_id, "DISCONNECTED"), "ERROR"
        if not self.authenticated:
            return encode_response("NACK", command_id, "AUTH_REQUIRED"), "DENIED"

        try:
            command = decode_command_packet(packet)
        except ProtocolError as exc:
            return encode_response("NACK", exc.command_id, exc.code), "ERROR"

        result, _message = self.execute_command(command.device_id, command.action)
        if result != "SUCCESS":
            return encode_response("NACK", command.command_id, result), result

        return encode_response("ACK", command.command_id, "SUCCESS"), "SUCCESS"

    def total_active_power(self):
        return sum(
            device["power_w"]
            for device in self.devices.values()
            if device["on"]
        )
