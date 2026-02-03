# Python Video Call App (Streamlit + WebRTC)

A minimal room-based video call demo built with **Streamlit** and **streamlit-webrtc**.

## Requirements
- Python 3.9+ recommended

## Install
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Run
```bash
streamlit run app.py
```

## Use
1. Open the app in two browser tabs/devices.
2. Create a room in one tab.
3. Join with the same Room ID in the other.

## Notes
- Uses a public Google STUN server. Some networks require TURN for reliable connectivity.
- Chat in this single-file demo is per-session (not shared across users). For shared chat, add Redis/DB.
