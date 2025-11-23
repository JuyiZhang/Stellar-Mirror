"""PySide6 GUI for Stellar Mirror prototype."""
import sys
import threading
import time
import os
import winreg
from pathlib import Path

from PySide6 import QtWidgets, QtCore, QtGui

from .broadcast import Broadcaster
from .capture import capture_screen_jpeg


class StellarApp(QtWidgets.QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.window = QtWidgets.QWidget()
        self.window.setWindowTitle("Stellar Mirror - Prototype")
        self._build_ui()
        self.broadcaster = None
        self.sending = False

    def _build_ui(self):
        layout = QtWidgets.QVBoxLayout()

        # Basics group
        basics = QtWidgets.QGroupBox("Basics")
        b_layout = QtWidgets.QFormLayout()
        self.friendly_name = QtWidgets.QLineEdit("Stella's Computer")
        self.password = QtWidgets.QLineEdit()
        self.password.setEchoMode(QtWidgets.QLineEdit.Password)
        self.autostart_chk = QtWidgets.QCheckBox("Autostart at Boot")
        self.autostart_chk.stateChanged.connect(self._on_autostart_changed)
        b_layout.addRow("Friendly name:", self.friendly_name)
        b_layout.addRow("Password:", self.password)
        b_layout.addRow(self.autostart_chk)
        basics.setLayout(b_layout)
        layout.addWidget(basics)

        # Casting group
        casting = QtWidgets.QGroupBox("Casting")
        c_layout = QtWidgets.QFormLayout()
        self.broadcast_btn = QtWidgets.QPushButton("Start Broadcast")
        self.broadcast_btn.setCheckable(True)
        self.broadcast_btn.toggled.connect(self._on_broadcast_toggled)
        self.quality_slider = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.quality_slider.setMinimum(10)
        self.quality_slider.setMaximum(95)
        self.quality_slider.setValue(60)
        self.mode_combo = QtWidgets.QComboBox()
        self.mode_combo.addItems(["Game", "Picture", "Balance"])
        self.depth_chk = QtWidgets.QCheckBox("Depth on device")
        self.rendering_chk = QtWidgets.QCheckBox("Rendering on device")
        c_layout.addRow("Broadcast:", self.broadcast_btn)
        c_layout.addRow("Quality:", self.quality_slider)
        c_layout.addRow("Mode:", self.mode_combo)
        c_layout.addRow(self.depth_chk)
        c_layout.addRow(self.rendering_chk)
        casting.setLayout(c_layout)
        layout.addWidget(casting)

        # Pointer control
        self.pointer_chk = QtWidgets.QCheckBox("Device pointer control")
        layout.addWidget(self.pointer_chk)

        # Status
        self.status = QtWidgets.QLabel("Ready")
        layout.addWidget(self.status)

        self.window.setLayout(layout)
        self.window.resize(560, 380)
        self.window.show()

    def _on_autostart_changed(self, state):
        enable = state == QtCore.Qt.Checked
        try:
            set_autostart(enable)
            self.status.setText("Autostart enabled" if enable else "Autostart disabled")
        except Exception as e:
            self.status.setText(f"Autostart error: {e}")

    def _on_broadcast_toggled(self, checked):
        if checked:
            self.broadcast_btn.setText("Stop Broadcast")
            self.start_broadcast()
        else:
            self.broadcast_btn.setText("Start Broadcast")
            self.stop_broadcast()

    def start_broadcast(self):
        name = self.friendly_name.text().strip() or "StellarMirror"
        port = 50000
        self.broadcaster = Broadcaster(name=name, port=port)
        try:
            # register with local IP 0.0.0.0 (demo)
            self.broadcaster.register_service(ip="127.0.0.1")
        except Exception:
            # ignore zeroconf failures in prototype
            pass

        quality = self.quality_slider.value()

        def provider():
            try:
                return capture_screen_jpeg(quality=quality)
            except Exception:
                return b""

        self.broadcaster.start_sending(frame_provider=provider, interval=0.25)
        self.status.setText("Broadcasting (demo) on UDP port 50000")

    def stop_broadcast(self):
        if self.broadcaster:
            self.broadcaster.close()
            self.broadcaster = None
        self.status.setText("Stopped")


def set_autostart(enable: bool, name: str = "StellarMirror"):
    """Set or remove a Run key in HKCU for autostart."""
    run_key = r"Software\Microsoft\Windows\CurrentVersion\Run"
    exe = sys.executable
    script = Path(__file__).resolve().parents[1] / "main.py"
    cmd = f'"{exe}" "{script}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as key:
        if enable:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, cmd)
        else:
            try:
                winreg.DeleteValue(key, name)
            except FileNotFoundError:
                pass


if __name__ == "__main__":
    app = StellarApp(sys.argv)
    sys.exit(app.exec_())
