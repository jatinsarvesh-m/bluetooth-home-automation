"""Deterministic communication-link simulator (not a real Bluetooth driver)."""


class CommunicationChannel:
    def __init__(self):
        self.sent = 0
        self.ack = 0
        self.nack = 0
        self.timeouts = 0

    def transmit(self, controller, packet, latency_ms=35, timeout_ms=500):
        """Transmit a packet through a simulated link and return response/status/time."""
        latency_ms = max(0, float(latency_ms))
        timeout_ms = max(0, float(timeout_ms))
        self.sent += 1

        if latency_ms > timeout_ms:
            from src.protocol import encode_response, extract_command_id

            command_id = extract_command_id(packet) or "0000"
            response = encode_response("NACK", command_id, "TIMEOUT")
            self.nack += 1
            self.timeouts += 1
            return response, "TIMEOUT", latency_ms

        response, status = controller.process_packet(packet)
        if response.startswith("@ACK|"):
            self.ack += 1
        else:
            self.nack += 1
        return response, status, latency_ms

    @property
    def stats(self):
        success_rate = (self.ack / self.sent * 100) if self.sent else 0.0
        return {
            "sent": self.sent,
            "ack": self.ack,
            "nack": self.nack,
            "timeouts": self.timeouts,
            "success_rate": success_rate,
        }
