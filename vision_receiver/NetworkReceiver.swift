import Foundation
import Network
import SwiftUI
import ImageIO

@MainActor
final class NetworkReceiver: ObservableObject {
    @Published var latestImage: Image? = nil
    @Published var statusText: String = "Idle"

    private var connection: NWConnection?
    private var receiveQueue = DispatchQueue(label: "NetworkReceiver")

    /// Connect to a specific NWEndpoint (service) and start receiving UDP datagrams.
    func connect(to endpoint: NWEndpoint) {
        disconnect()
        statusText = "Resolving..."

        // Resolve service endpoint to host+port
        switch endpoint {
        case let .service(name: _, type: _, domain: _, interface: _):
            // Create a connection which will resolve the service automatically
            // Use UDP parameters since broadcaster uses UDP
            let params = NWParameters.udp
            let conn = NWConnection(to: endpoint, using: params)
            self.connection = conn

            conn.stateUpdateHandler = { [weak self] newState in
                Task { @MainActor in
                    switch newState {
                    case .ready:
                        self?.statusText = "Connected (ready)"
                        self?.receiveLoop()
                    case .failed(let err):
                        self?.statusText = "Failed: \(err.localizedDescription)"
                        self?.disconnect()
                    case .cancelled:
                        self?.statusText = "Cancelled"
                    default:
                        self?.statusText = "State: \(newState)"
                    }
                }
            }

            conn.start(queue: receiveQueue)
            statusText = "Connecting..."

        default:
            statusText = "Unsupported endpoint type"
        }
    }

    func disconnect() {
        connection?.cancel()
        connection = nil
        Task { @MainActor in
            self.statusText = "Idle"
        }
    }

    /// Receive loop for UDP-style messages. Calls receiveMessage repeatedly.
    private func receiveLoop() {
        guard let conn = connection else { return }

        conn.receiveMessage { [weak self] data, context, isComplete, error in
            if let error = error {
                Task { @MainActor in self?.statusText = "Receive error: \(error.localizedDescription)" }
                return
            }

            if let data = data, !data.isEmpty {
                self?.handleDatagram(data)
            }

            // Continue receiving
            self?.receiveLoop()
        }
    }

    /// Parse datagram according to prototype header and set latestImage.
    private func handleDatagram(_ data: Data) {
        // Expected header: ASCII 'SMIR' (4 bytes) + 4-byte big-endian length + JPEG bytes
        guard data.count >= 8 else { return }
        let header = data.prefix(4)
        if let headerString = String(data: header, encoding: .ascii), headerString == "SMIR" {
            let lenRange = 4..<8
            let lenData = data.subdata(in: lenRange)
            let frameLength = Int(lenData.withUnsafeBytes { $0.load(as: UInt32.self).bigEndian })
            let jpeg = data.subdata(in: 8..<data.count) // may be truncated
            // Try to decode jpeg to CGImage
            if let cg = cgImageFromJPEGData(jpeg) {
                let img = Image(decorative: cg, scale: 1.0, orientation: .up)
                Task { @MainActor in
                    self.latestImage = img
                    self.statusText = "Received frame (\(jpeg.count) bytes, expected \(frameLength))"
                }
            }
        } else {
            // If header missing, try decoding full payload as JPEG directly
            if let cg = cgImageFromJPEGData(data) {
                let img = Image(decorative: cg, scale: 1.0, orientation: .up)
                Task { @MainActor in
                    self.latestImage = img
                    self.statusText = "Received JPEG frame (no header)"
                }
            }
        }
    }

    private func cgImageFromJPEGData(_ data: Data) -> CGImage? {
        guard let src = CGImageSourceCreateWithData(data as CFData, nil) else { return nil }
        return CGImageSourceCreateImageAtIndex(src, 0, nil)
    }
}
