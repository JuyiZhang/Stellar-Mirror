# Vision Pro (SwiftUI) Receiver — Prototype

This folder contains a small prototype SwiftUI app for Vision Pro (visionOS / SwiftUI) that:
- Discovers Stellar Mirror broadcasters on the local network using Bonjour (service type `_stellar._udp.`)
- Shows a list of discovered devices
- Lets the user select a device and establish a connection
- Receives UDP datagrams containing JPEG frames and displays the latest frame in the UI

Notes
- This is a prototype intended to be opened in Xcode (an Xcode project or package is not included here). You can create a new SwiftUI App in Xcode and add the files in this folder.
- The app uses Network.framework's `NWBrowser` to discover services and `NWConnection` (UDP) to receive frames.
- The prototype expects the broadcaster to send a small header of 4 bytes ASCII `SMIR` followed by a 4-byte big-endian length, then JPEG bytes (this matches the demo broadcaster in the Python prototype). It handles single-packet frames only.

How to use
1. Create a new SwiftUI App (visionOS target) in Xcode and add these files to the target.
2. Ensure the app has Network permissions if necessary for network access in your environment.
3. Run on Vision Pro (device) or simulator with network access.
4. Select the discovered broadcaster and tap Connect. The latest received JPEG will display in the main view.

Next steps / production improvements
- Implement proper fragmentation and reassembly for large frames.
- Use a reliable transport or an RTP-like protocol for ordering and loss resilience.
- Implement authentication and encrypted transport (TLS / DTLS / secure handshake).
- Use more efficient image upload (HEIF or hardware-accelerated codecs) and/or GPU texture upload for low-latency rendering in RealityKit/Metal.
