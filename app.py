import streamlit as st

from src.controller import HomeController
from src.communication import CommunicationChannel
from src.protocol import build_command_packet, extract_command_id
from src.storage import (
    initialize_db,
    log_event,
    log_communication,
    get_recent_events,
    get_recent_communications,
)

st.set_page_config(
    page_title="Bluetooth Home Automation",
    page_icon="🏠",
    layout="wide",
)
initialize_db()

if "controller" not in st.session_state:
    st.session_state.controller = HomeController()
if "channel" not in st.session_state:
    st.session_state.channel = CommunicationChannel()
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "next_command_id" not in st.session_state:
    st.session_state.next_command_id = 1

controller = st.session_state.controller
channel = st.session_state.channel

st.title("Bluetooth-Based Home Automation")
st.caption("Software simulation of a Bluetooth-connected embedded home controller · Version 1.1")

with st.sidebar:
    st.header("Connection")
    if controller.connected:
        st.success("Virtual Bluetooth device connected")
        if st.button("Disconnect", use_container_width=True):
            controller.disconnect()
            st.session_state.authenticated = False
            log_event("SYSTEM", "DISCONNECT", "SUCCESS", "Virtual link closed")
            st.rerun()
    else:
        st.warning("Disconnected")
        if st.button("Connect to HOME_CTRL_01", use_container_width=True):
            controller.connect()
            log_event("SYSTEM", "CONNECT", "SUCCESS", "Virtual link established")
            st.rerun()

    st.divider()
    st.subheader("Command authentication")
    pin = st.text_input("Enter controller PIN", type="password", max_chars=8)
    if st.button("Authenticate", use_container_width=True):
        if not controller.connected:
            st.session_state.authenticated = False
            st.error("Connect to the controller first.")
        else:
            st.session_state.authenticated = controller.authenticate(pin)
            log_event(
                "SECURITY",
                "AUTHENTICATE",
                "SUCCESS" if st.session_state.authenticated else "DENIED",
                "PIN accepted" if st.session_state.authenticated else "Invalid PIN",
            )
        st.rerun()

    if st.session_state.authenticated:
        st.success("Authenticated")
    else:
        st.info("Authentication required to control appliances")
    st.caption("Demo PIN: 2468 (change DEFAULT_PIN in src/controller.py)")

    st.divider()
    st.subheader("Link simulation")
    latency_ms = st.slider("Simulated link latency (ms)", 1, 1000, 35, 5)
    timeout_ms = st.slider("Communication timeout (ms)", 50, 2000, 500, 50)
    st.caption("Latency is simulated; no real Bluetooth radio is used.")

st.subheader("Appliance dashboard")
devices = controller.devices
cols = st.columns(len(devices))

for col, (device_id, device) in zip(cols, devices.items()):
    with col:
        st.metric(
            device["name"],
            "ON" if device["on"] else "OFF",
            f'{device["power_w"]} W rated power',
        )
        st.write(f'**Status:** {"🟢 Running" if device["on"] else "⚪ Standby"}')
        if st.button(
            "Turn OFF" if device["on"] else "Turn ON",
            key=f"toggle_{device_id}",
            use_container_width=True,
        ):
            action = "OFF" if device["on"] else "ON"
            command_id = f'{st.session_state.next_command_id:04d}'
            st.session_state.next_command_id += 1
            packet = build_command_packet(command_id, device_id, action)
            response, status, elapsed = channel.transmit(
                controller, packet, latency_ms, timeout_ms
            )
            log_event(device_id, action, status, response)
            log_communication(command_id, packet, response, status, elapsed, device_id)
            st.rerun()

st.divider()
left, right = st.columns([1.05, 0.95])

with left:
    st.subheader("Communication protocol")
    st.caption("Packet format: @CMD|COMMAND_ID|DEVICE_ID|ACTION|CHECKSUM")
    device_choice = st.selectbox(
        "Target appliance",
        options=list(controller.devices.keys()),
        format_func=lambda key: controller.devices[key]["name"],
    )
    action_choice = st.selectbox("Action", ["ON", "OFF"])
    preview_id = f'{st.session_state.next_command_id:04d}'
    preview_packet = build_command_packet(preview_id, device_choice, action_choice)
    st.code(preview_packet, language="text")
    if st.button("Transmit packet", type="primary", use_container_width=True):
        command_id = f'{st.session_state.next_command_id:04d}'
        st.session_state.next_command_id += 1
        packet = build_command_packet(command_id, device_choice, action_choice)
        response, status, elapsed = channel.transmit(
            controller, packet, latency_ms, timeout_ms
        )
        log_event(device_choice, action_choice, status, response)
        log_communication(command_id, packet, response, status, elapsed, device_choice)
        if status == "SUCCESS":
            st.success(f"Controller response: {response}")
        else:
            st.error(f"Controller response: {response}")
        st.caption(f"Simulated response time: {elapsed:.2f} ms")

    with st.expander("Manual packet testing"):
        manual_packet = st.text_input(
            "Enter a packet to test validation",
            placeholder="@CMD|0009|LIGHT|ON|XX",
        )
        if st.button("Validate and transmit manual packet"):
            command_id = extract_command_id(manual_packet) or "0000"
            response, status, elapsed = channel.transmit(
                controller, manual_packet, latency_ms, timeout_ms
            )
            log_event("PROTOCOL", manual_packet, status, response)
            log_communication(
                command_id, manual_packet, response, status, elapsed, "PROTOCOL"
            )
            st.write(f"**Response:** `{response}`")
            st.write(f"**Result:** {status}")

with right:
    st.subheader("Energy estimate")
    total_w = controller.total_active_power()
    st.metric("Current active load", f"{total_w} W")
    hours = st.number_input(
        "Estimated operating hours per day",
        min_value=0.0,
        max_value=24.0,
        value=8.0,
        step=0.5,
    )
    daily_kwh = total_w * hours / 1000
    st.metric("Estimated daily energy", f"{daily_kwh:.3f} kWh")
    tariff = st.number_input(
        "Electricity tariff (₹/kWh)",
        min_value=0.0,
        value=8.0,
        step=0.5,
    )
    st.metric("Estimated daily cost", f"₹{daily_kwh * tariff:.2f}")

st.divider()
st.subheader("Communication statistics")
stats = channel.stats
metric_cols = st.columns(4)
metric_cols[0].metric("Packets sent", stats["sent"])
metric_cols[1].metric("ACK", stats["ack"])
metric_cols[2].metric("NACK", stats["nack"])
metric_cols[3].metric("Success rate", f'{stats["success_rate"]:.1f}%')

st.subheader("Recent communication packets")
communications = get_recent_communications(limit=15)
if communications:
    st.dataframe(communications, use_container_width=True, hide_index=True)
else:
    st.info("No communication packets recorded yet.")

st.subheader("Command and event history")
events = get_recent_events(limit=20)
if events:
    st.dataframe(events, use_container_width=True, hide_index=True)
else:
    st.info("No events recorded yet.")

st.caption(
    "Educational software simulator only. It does not establish a physical Bluetooth "
    "connection or control real appliances."
)
