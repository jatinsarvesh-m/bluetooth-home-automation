# Architecture

## Layers
1. Presentation: Streamlit dashboard.
2. Packet protocol: packet generation, checksum and validation.
3. Communication channel: deterministic simulated latency and timeout.
4. Controller: connection/authentication checks and appliance state.
5. Persistence: SQLite event and packet history.

## Packet flow
1. Dashboard creates `@CMD|ID|DEVICE|ACTION|CHECKSUM`.
2. Communication simulator checks whether configured latency exceeds timeout.
3. Controller checks connection and authentication.
4. Protocol module validates packet structure, ID, checksum, device and action.
5. Controller updates the virtual appliance state.
6. Controller returns an ACK or NACK response.
7. Dashboard stores packet, response, result and simulated latency in SQLite.

## Energy estimate
Active power is the sum of configured rated power values for devices whose simulated state is ON.

Daily energy (kWh) = Active power (W) × operating hours / 1000.

Daily cost = Daily energy (kWh) × tariff (₹/kWh).

These are estimates, not measured consumption.
