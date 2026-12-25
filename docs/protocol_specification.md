# Protocol Specification — Version 1.1

## Command packet
`@CMD|COMMAND_ID|DEVICE_ID|ACTION|CHECKSUM`

- Start marker: `@CMD`
- Command ID: exactly four decimal digits
- Device ID: `LIGHT`, `FAN`, or `AC`
- Action: `ON` or `OFF`
- Checksum: two uppercase hexadecimal characters

## Checksum
The checksum is the 8-bit XOR of UTF-8 bytes in the payload:
`CMD|COMMAND_ID|DEVICE_ID|ACTION`

The start marker `@` and checksum field are excluded.

## Responses
Success:
`@ACK|COMMAND_ID|SUCCESS|CHECKSUM`

Failure:
`@NACK|COMMAND_ID|ERROR_CODE|CHECKSUM`

Response checksum is calculated over:
`ACK|COMMAND_ID|CODE` or `NACK|COMMAND_ID|CODE`.

## Error codes
- `INVALID_FORMAT`
- `INVALID_COMMAND_ID`
- `INVALID_CHECKSUM`
- `UNKNOWN_DEVICE`
- `INVALID_ACTION`
- `DISCONNECTED`
- `AUTH_REQUIRED`
- `TIMEOUT`

## Timeout model
If configured simulated link latency is greater than the configured timeout, the communication layer returns `TIMEOUT` and does not pass the packet to the controller.

## Security note
The XOR checksum is intended only for basic accidental-corruption detection. It does not provide cryptographic integrity or authentication.
