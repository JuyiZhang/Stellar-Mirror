import SwiftUI
import Network

struct ContentView: View {
    @StateObject private var discovery = DeviceDiscovery()
    @StateObject private var receiver = NetworkReceiver()
    @State private var selectedDevice: DiscoveredDevice? = nil

    var body: some View {
        NavigationView {
            List(selection: $selectedDevice) {
                Section(header: Text("Available Devices")) {
                    ForEach(discovery.devices) { device in
                        HStack {
                            Text(device.name)
                            Spacer()
                            Button(action: {
                                select(device: device)
                            }, label: {
                                Text("Connect")
                            })
                        }
                    }
                }
            }
            .listStyle(.plain)
            .navigationTitle("Stellar Receiver")
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button(action: { discovery.start() }) { Text("Refresh") }
                }
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: { disconnect() }) { Text("Disconnect") }
                }
            }

            VStack {
                if let img = receiver.latestImage {
                    img
                        .resizable()
                        .scaledToFit()
                        .frame(maxWidth: 1024, maxHeight: 768)
                } else {
                    Text("No frame received yet")
                        .font(.headline)
                        .foregroundStyle(.secondary)
                }

                Text(receiver.statusText)
                    .font(.footnote)
                    .padding(.top, 8)
            }
            .padding()
        }
        .onAppear {
            discovery.start()
        }
        .onDisappear {
            discovery.stop()
            receiver.disconnect()
        }
    }

    private func select(device: DiscoveredDevice) {
        selectedDevice = device
        receiver.connect(to: device.endpoint)
    }

    private func disconnect() {
        receiver.disconnect()
    }
}

struct ContentView_Previews: PreviewProvider {
    static var previews: some View {
        ContentView()
    }
}
