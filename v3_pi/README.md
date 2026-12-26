# DMX Music Light Controller, Version 3 (Raspberry Pi 4)

Plays a song and drives DMX lights in time with it from a Raspberry Pi 4. No ESP32 is needed.

## 1. What you need
- Raspberry Pi 4 with Raspberry Pi OS (desktop), power supply and SD card
- USB to RS-485 converter (for example SmartElex CH340C)
- DMX lights with 3-pin DMX input, set to address `d001`
- Amplifier and speakers, with a 3.5 mm AUX cable

## 2. Wiring
| Converter | DMX 3-pin connector |
|---|---|
| A (D+) | Pin 3 |
| B (D-) | Pin 2 |
| GND | Pin 1 |

- Connect the first light's DMX output to the next light's input.
- Fit a 120 ohm terminator between pins 2 and 3 at the last light.
- One RS-485 output is rated for about 32 loads. For larger installations, use DMX splitters.

## 3. One-time setup
Connect the Pi to the internet, open Terminal and run:

```bash
sudo apt update
sudo apt install -y git python3-venv python3-tk libportaudio2 ffmpeg
cd ~
git clone https://github.com/theonlysaurabh/DMX_Controller.git
cd DMX_Controller/v3_pi
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
sudo usermod -a -G dialout $USER
sudo reboot
```

## 4. Add songs
Copy your audio files (`.mp3`, `.wav`, `.ogg`, `.flac`, `.m4a`) into `DMX_Controller/v3_pi`.

## 5. Start the program
```bash
cd ~/DMX_Controller/v3_pi
source venv/bin/activate
python3 gui.py
```

## 6. Operate
1. Plug in the converter and the AUX cable, then switch on the lights and amplifier.
2. Right-click the volume icon and choose the AUX (headphone) output.
3. Click **Refresh Ports** and select the converter, usually `/dev/ttyUSB0`.
4. Click **Test Lights** and confirm that the lights respond.
5. Click **Refresh Songs** and select a song.
6. Click **Analyze Song** (once per song), or **Analyze All Missing**.
7. Choose **Loop Once**, **Loop Single** or **Loop All**.
8. Click **STOP** before unplugging or shutting down.

## 7. Start automatically at login (optional)
```bash
mkdir -p ~/.config/autostart
cat > ~/.config/autostart/dmx.desktop << EOF
[Desktop Entry]
Type=Application
Name=DMX Controller
Path=$HOME/DMX_Controller/v3_pi
Exec=$HOME/DMX_Controller/v3_pi/venv/bin/python gui.py
EOF
```

## 8. Update to the latest code
```bash
cd ~/DMX_Controller
git pull
```

## 9. Troubleshooting
| Problem | What to check |
|---|---|
| No port listed | Replug the converter and run `ls /dev/ttyUSB*` |
| Permission denied on port | Repeat the `usermod` command and reboot |
| Lights do not respond | Swap A and B; check address `d001` |
| Lights flicker | Check the terminator, cable joints and use of splitters |
| No sound | Check the selected audio output and amplifier input |
| `No module named ...` | Activate `venv`, then run `pip install -r requirements.txt` |
