"""Simple broadcaster: Zeroconf advertisement + UDP frame sender."""
import socket
import threading
import time
from zeroconf import ServiceInfo, Zeroconf


class Broadcaster:
    def __init__(self, name="StellarMirror", port=50000, service_type="_stellar._udp.local."):
        self.name = name
        self.port = port
        self.service_type = service_type
        self.zeroconf = None
        self.info = None
        self.sock = None
        self.sending = False
        self.thread = None

    def register_service(self, ip='0.0.0.0'):
        desc = {"name": self.name}
        self.zeroconf = Zeroconf()
        info = ServiceInfo(
            type_=self.service_type,
            name=f"{self.name}.{self.service_type}",
            addresses=[socket.inet_aton(ip)],
            port=self.port,
            properties=desc,
            server=f"{self.name}.local.",
        )
        self.info = info
        self.zeroconf.register_service(info)

    def unregister_service(self):
        if self.zeroconf and self.info:
            try:
                self.zeroconf.unregister_service(self.info)
            except Exception:
                pass
            self.zeroconf.close()
            self.zeroconf = None
            self.info = None

    def start_udp_socket(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # allow broadcast
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    def stop_udp_socket(self):
        if self.sock:
            try:
                self.sock.close()
            except Exception:
                pass
            self.sock = None

    def start_sending(self, frame_provider, interval=0.2, target_ip="<broadcast>"):
        """Start a background thread that calls frame_provider() to get bytes and sends them via UDP.

        frame_provider: callable -> bytes
        interval: seconds between frames
        target_ip: destination IP or '<broadcast>'
        """
        if self.sending:
            return
        self.start_udp_socket()
        self.sending = True

        def run():
            while self.sending:
                try:
                    data = frame_provider()
                    if not data:
                        time.sleep(interval)
                        continue
                    # chunking naive: send as one UDP datagram (demo only)
                    addr = ("255.255.255.255" if target_ip == "<broadcast>" else target_ip, self.port)
                    # prefix small header so receiver can identify frame start (demo)
                    header = b"SMIR" + (len(data)).to_bytes(4, "big")
                    packet = header + data[:60000]
                    self.sock.sendto(packet, addr)
                except Exception:
                    # swallows errors in demo
                    pass
                time.sleep(interval)

        self.thread = threading.Thread(target=run, daemon=True)
        self.thread.start()

    def stop_sending(self):
        self.sending = False
        if self.thread:
            self.thread.join(timeout=1.0)
        self.stop_udp_socket()

    def close(self):
        self.stop_sending()
        self.unregister_service()


if __name__ == "__main__":
    # demo: register a service for a few seconds
    b = Broadcaster(name="StellarDemo", port=50000)
    b.register_service(ip="127.0.0.1")
    time.sleep(3)
    b.unregister_service()
