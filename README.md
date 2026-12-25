# Bluetooth-Based Home Automation System

**Internship Project 1 · Version 1.1 · Software simulation**

## Project scope
A software simulation of a Bluetooth-connected embedded home controller. The application models a virtual communication link, validates structured command packets, authenticates users, switches simulated appliances, estimates energy use, and records communication events.

**Simulation boundary:** This project does not establish a real Bluetooth connection and does not control physical appliances. The communication latency and timeout are simulated.

## Features
- Virtual controller connect/disconnect
- PIN-gated appliance control
- Three simulated loads: light, fan, and air conditioner
- Structured packet format with command ID and XOR checksum
- Packet validation and ACK/NACK responses
- Simulated communication latency and timeout
- Communication statistics and SQLite event history
- Estimated active load, daily energy, and daily cost
- Automated unit tests

## Technology
- Python 3.10+
- Streamlit
- SQLite
- Pytest

## Run locally
```bash
python -m venv venv
```

Windows PowerShell activation:
```powershell
venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:
```cmd
venv\Scripts\activate.bat
```

Or run without activating the environment:
```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m streamlit run app.py
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Start:
```bash
streamlit run app.py
```

## Demo credentials
PIN: `2468`. Change `DEFAULT_PIN` in `src/controller.py` for a customized demonstration. This is demonstration authentication, not production-grade security.

## Packet protocol
Command format:
```text
@CMD|COMMAND_ID|DEVICE_ID|ACTION|CHECKSUM
```

Example packet:
```text
@CMD|0001|LIGHT|ON|<two-digit XOR checksum>
```

Device IDs: `LIGHT`, `FAN`, `AC`.
Actions: `ON`, `OFF`.
Command IDs: four decimal digits.

ACK example:
```text
@ACK|0001|SUCCESS|<checksum>
```

NACK example:
```text
@NACK|0001|INVALID_CHECKSUM|<checksum>
```

The checksum is an 8-bit XOR over the ASCII/UTF-8 bytes of the packet payload excluding the leading `@` and checksum field.

## Tests
```bash
pytest -q
```

## Project structure
- `app.py`: Streamlit dashboard
- `src/controller.py`: virtual controller and packet processing
- `src/protocol.py`: packet encoding, checksum and validation
- `src/communication.py`: simulated link latency and timeout
- `src/storage.py`: SQLite event and communication logging
- `tests/`: automated tests
- `docs/`: architecture and protocol specification

## Limitations and future work
- Replace the simulated channel with a real Bluetooth serial transport for hardware deployment.
- The XOR checksum detects some accidental data corruption but is not cryptographic authentication.
- The demo PIN is hardcoded; production systems need secure credential storage and authenticated encryption.
- Communication latency is deterministic simulation, not measured radio performance.
- Appliance power values are illustrative ratings, not measured consumption.

## Internship details
- Internship ID: CIS1171
- Full name: Jatin Sarvesh M
- Number of weeks: 4
- Project name: Bluetooth-Based Home Automation System
- Project scope: Software simulation of Bluetooth-style command communication and home appliance control.
---

## Application Screenshots

### 1. Appliance Dashboard
![Appliance Dashboard](screenshots/appliance%20dashboard.png)

### 2. Communication Protocol
![Communication Protocol](screenshots/communication-protocol.png)

### 3. Communication Statistics
![Communication Statistics](screenshots/communication-statistics.png)

### 4. Error Handling
![Error Handling](screenshots/error.png)

### 5. Timeout Handling
![Timeout Handling](screenshots/timeout.png)