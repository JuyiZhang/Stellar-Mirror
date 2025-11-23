# Stellar Mirror
Stellar Mirror is a mirroring software on windows that allows you to project your screen or window on to mixed reality space. Unlocking an entire new dimension whether it is for leisure, work, or entertainment
![User Interface](user_interface.png)
## Functionalities
- [ ] Autostart 
- [ ] Broadcasting
- [ ] Casting
- [ ] 3D Generation
- [ ] Device pointer control
### Autostart
The program can be configured to automatically start from boot, enable a headless operation
### Broadcasting
The program is able to broadcast its own IP address and a friendly name in the local network using Bonjour service. Enabling vision pro application to automatically connect in a headless environment. The user is also able to connect with the displayed IP address
### Casting
The program has two casting mode - Window mode and Screen mode. Window mode will be able to share a specific window with vision pro and each window will be displayed as a separate window in vision pro. Screen mode is traditional screen casting

The casting backend is via UDP
### Quality
The casting quality can be set with program. Higher quality require higher bandwidth and can result in some connection loss
### Connection Mode
The connection mode are split into two buttons
#### Casting mode
- Game mode: Prioritizing quality and latency over bandwidth, will have the highest bandwidth allocation
- Picture mode: Prioritizing quality but have slower capture speed, will have the lowest bandwidth allocation
- Balance mode: Balancing quality and latency
#### 3D Generation Mode
The button toggles 3D generation of the window similar to the spatial image. The toggle of depth on device make the machine learning estimation on the vision pro, and the rendering on device make the 3D rendering on the vision pro
### Device Pointer Control
Use device pointer to control the windows desktop like a mouse 