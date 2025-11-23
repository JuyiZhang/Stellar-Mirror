import Foundation
import Network
import Combine

struct DiscoveredDevice: Identifiable, Hashable {
    let id = UUID()
    let name: String
    let endpoint: NWEndpoint
}

/// Discovers services of type _stellar._udp. on the local network using NWBrowser.
final class DeviceDiscovery: ObservableObject {
    @Published private(set) var devices: [DiscoveredDevice] = []

    private var browser: NWBrowser?
    private var queue = DispatchQueue(label: "DeviceDiscovery")

    func start() {
        let params = NWParameters.udp
        let descriptor = NWBrowser.Descriptor.bonjour(type: "_stellar._udp.", domain: nil)
        let browser = NWBrowser(descriptor: descriptor, using: params)
        self.browser = browser

        browser.stateUpdateHandler = { newState in
            print("Browser state: \(newState)")
        }

        browser.browseResultsChangedHandler = { [weak self] results, changes in
            guard let self = self else { return }
            var list: [DiscoveredDevice] = []
            for result in results {
                switch result.endpoint {
                case let .service(name: svcName, type: _, domain: _, interface: _):
                    // keep the NWEndpoint.service so we can resolve later
                    list.append(DiscoveredDevice(name: svcName, endpoint: result.endpoint))
                default:
                    break
                }
            }
            DispatchQueue.main.async {
                self.devices = list
            }
        }

        browser.start(queue: queue)
    }

    func stop() {
        browser?.cancel()
        browser = nil
        DispatchQueue.main.async { [weak self] in
            self?.devices = []
        }
    }
}
