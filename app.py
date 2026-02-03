import uuid
from datetime import datetime

import streamlit as st
from streamlit_webrtc import RTCConfiguration, WebRtcMode, webrtc_streamer

# -----------------------------
# Page config + basic styling
# -----------------------------
st.set_page_config(
    page_title="Python Video Call App",
    page_icon="🎥",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
.block-container { padding-top: 1.25rem; padding-bottom: 2rem; }

.card {
    border: 1px solid rgba(120,120,120,0.25);
    border-radius: 14px;
    padding: 16px 16px 10px 16px;
    background: rgba(127,127,127,0.06);
}

.app-title {
    font-size: 2.0rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    margin-bottom: 0.25rem;
}

.muted {
    opacity: 0.75;
    font-size: 0.95rem;
}

hr { margin: 0.75rem 0 1rem 0; opacity: 0.25; }

.stButton > button {
    border-radius: 10px;
    padding: 0.55rem 0.9rem;
    font-weight: 600;
}

.stTextInput input {
    border-radius: 10px !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# -----------------------------
# WebRTC configuration
# -----------------------------
RTC_CONFIG = RTCConfiguration(
    {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
)

# -----------------------------
# Session state initialization
# -----------------------------
if "page" not in st.session_state:
    st.session_state.page = "home"  # home | room

if "room_id" not in st.session_state:
    st.session_state.room_id = ""

if "display_name" not in st.session_state:
    st.session_state.display_name = "Guest"

if "chat" not in st.session_state:
    st.session_state.chat = []  # per-session chat

if "cam_on" not in st.session_state:
    st.session_state.cam_on = True

if "mic_on" not in st.session_state:
    st.session_state.mic_on = True


# -----------------------------
# Helpers
# -----------------------------

def now_ts() -> str:
    return datetime.now().strftime("%H:%M:%S")


def normalize_room_id(room_id: str) -> str:
    return room_id.strip()


def goto_room(room_id: str) -> None:
    st.session_state.room_id = normalize_room_id(room_id)
    st.session_state.page = "room"


def goto_home() -> None:
    st.session_state.page = "home"
    st.session_state.room_id = ""


# -----------------------------
# Header
# -----------------------------
col_a, col_b = st.columns([0.72, 0.28], vertical_alignment="center")
with col_a:
    st.markdown('<div class="app-title">Python Video Call App</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="muted">Room-based video calling with Streamlit + WebRTC</div>',
        unsafe_allow_html=True,
    )

with col_b:
    st.caption("Tip: Streamlit supports dark/light theme via settings.")

st.markdown("<hr/>", unsafe_allow_html=True)


# -----------------------------
# Home page
# -----------------------------
if st.session_state.page == "home":
    left, right = st.columns([0.58, 0.42], vertical_alignment="top")

    with left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Create a room")
        st.write("Generate a new room ID and share it with others.")

        if st.button("➕ Create Room", use_container_width=True):
            new_room = str(uuid.uuid4())[:8]
            goto_room(new_room)

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card" style="margin-top:14px;">', unsafe_allow_html=True)
        st.subheader("Join a room")
        room_input = st.text_input("Room ID", placeholder="e.g., a1b2c3d4")

        join_cols = st.columns([0.55, 0.45], vertical_alignment="center")
        with join_cols[0]:
            if st.button("🔗 Join Room", use_container_width=True):
                rid = normalize_room_id(room_input)
                if not rid:
                    st.error("Please enter a Room ID.")
                else:
                    goto_room(rid)

        with join_cols[1]:
            st.caption("Share the same Room ID with others.")

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("Your name (optional)")

        name = st.text_input("Display name", value=st.session_state.display_name)
        st.session_state.display_name = name.strip() or "Guest"

        st.markdown("#### What this app does")
        st.write(
            "- Peer-to-peer WebRTC audio/video\n"
            "- Simple room flow (no login)\n"
            "- Camera/Mic toggles\n"
            "- Optional chat panel"
        )

        st.markdown("</div>", unsafe_allow_html=True)


# -----------------------------
# Room page
# -----------------------------
else:
    room_id = st.session_state.room_id

    top_l, top_r = st.columns([0.7, 0.3], vertical_alignment="center")
    with top_l:
        st.subheader(f"Room: `{room_id}`")
        st.caption("Share this Room ID with others to join the same call.")

    with top_r:
        if st.button("⟵ Leave call", use_container_width=True):
            goto_home()
            st.rerun()

    st.markdown("<hr/>", unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns([0.25, 0.25, 0.25, 0.25], vertical_alignment="center")
    with c1:
        st.session_state.cam_on = st.toggle("📷 Camera", value=st.session_state.cam_on)
    with c2:
        st.session_state.mic_on = st.toggle("🎙️ Mic", value=st.session_state.mic_on)
    with c3:
        st.caption(f"Name: **{st.session_state.display_name}**")
    with c4:
        st.caption("Network: STUN enabled (basic NAT traversal)")

    video_col, chat_col = st.columns([0.68, 0.32], vertical_alignment="top")

    with video_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Call")

        webrtc_streamer(
            key=f"room-{room_id}",
            mode=WebRtcMode.SENDRECV,
            rtc_configuration=RTC_CONFIG,
            media_stream_constraints={
                "video": st.session_state.cam_on,
                "audio": st.session_state.mic_on,
            },
            async_processing=True,
        )

        st.caption(
            "If you can’t connect on a restrictive network, add a TURN server to rtc_configuration."
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with chat_col:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("### Chat (optional)")

        if st.session_state.chat:
            for item in st.session_state.chat[-50:]:
                st.markdown(f"**{item['name']}** · `{item['ts']}`  \n{item['msg']}")
                st.write("---")
        else:
            st.caption("No messages yet.")

        msg = st.text_input("Message", placeholder="Type a message and press Enter…")
        send = st.button("➡️ Send", use_container_width=True)
        if send and msg.strip():
            st.session_state.chat.append(
                {"ts": now_ts(), "name": st.session_state.display_name, "msg": msg.strip()}
            )
            st.rerun()

        st.caption(
            "Note: This chat is stored per user session. "
            "For a shared-room chat across all users, use Redis/DB or a websocket service."
        )
        st.markdown("</div>", unsafe_allow_html=True)
