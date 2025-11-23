# Stellar Mirror — Python prototype

This folder contains a small prototype of the app described in `README.md`.

What this prototype includes
- A PySide6 GUI (`main.py` -> `stellar_mirror.app`) with controls for:
  - Friendly name, password (UI only), autostart toggle, broadcast start/stop
  - Quality slider, mode chooser, 3D/depth and rendering toggles
- A capture utility (`stellar_mirror.capture`) that grabs the primary monitor and encodes a JPEG
- A broadcaster (`stellar_mirror.broadcast`) that advertises a Zeroconf service and sends JPEG payloads over UDP (demo)

Limitations / Notes
- This is a minimal demonstration and not a production-quality mirroring implementation.
- The UDP sender naively sends one datagram per frame and truncates large frames. A real implementation should use an RTP-like protocol, fragmentation, and flow control.
- Zeroconf registration is included (requires `zeroconf` package). If Zeroconf fails it will be ignored.
- Autostart modifies HKCU Run registry key. It points to the Python interpreter running `main.py`. Make sure the installed Python is appropriate.

How to run (Windows)
1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the app:

```powershell
python "main.py"
```

3. Click "Start Broadcast" to begin sending demo frames via UDP to broadcast address on port 50000.

Receiver
- This prototype does not include a receiver. To test, run a UDP listener that prints received datagrams. Note: frames may be large and truncated.

Next steps (suggested)
- Implement fragmentation and a proper streaming protocol (RTP/RTSP or custom with sequence numbers).
- Add window capture (per-window selection) and low-latency encoders (NVENC / hardware encoding on Windows).
- Implement a secure authentication and encrypted transport layer.
