"""Replaces the ESP32: accepts the same [0xFF, R, G, B, MASTER] packets
and sends them as DMX through a USB to RS485 converter."""
import threading
import time
import serial

BREAK_METHOD = "normal"   # change to "baud" if the lights do not respond
MIN_CH = 32               # same as the ESP32 sketch
STYLES = ("Same colour", "Colour shift", "Alternate on beat", "Light show")
# Set by the GUI: group start addresses and how the groups work together
zones = {"addresses": [1], "style": "Colour shift", "show": None}


def build_frame(rgbm, step):
    """One DMX frame for all groups. Channels: 1 R, 2 G, 3 B, 7 master."""
    addresses, style = zones["addresses"], zones["style"]
    frame = bytearray(max(MIN_CH, max(addresses) + 6) + 1)
    r, g, b, master = rgbm
    for i, address in enumerate(addresses):
        colour, level = [r, g, b], master
        if style == "Colour shift":              # red -> green -> blue
            colour = colour[-i:] + colour[:-i] if i else colour
        elif style == "Alternate on beat" and len(addresses) > 1:
            if step % len(addresses) != i:
                level = master * 35 // 100       # dimmed, never fully dark
        if style == "Light show" and zones["show"] is not None:
            *colour, level = (int(v) for v in zones["show"][i])
        frame[address:address + 3] = bytes(colour)
        frame[address + 6] = level
    return bytes(frame)


class DMXPort:
    def __init__(self, port, *_args, **_kwargs):
        self.port = port
        self._ser = serial.Serial(port, 250000, stopbits=serial.STOPBITS_TWO)
        self._rgbm = (0, 0, 0, 0)
        self._step, self._last_beat = 0, 0.0
        self._stop = threading.Event()
        self.is_open = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def write(self, packet):
        if len(packet) == 5 and packet[0] == 255:
            new, old = tuple(packet[1:]), self._rgbm
            changed = new[:3].index(max(new[:3])) != old[:3].index(max(old[:3]))
            if (changed or new[3] - old[3] > 40) and time.monotonic() - self._last_beat > 0.3:
                self._step += 1
                self._last_beat = time.monotonic()
            self._rgbm = new

    def _send(self):
        if BREAK_METHOD == "baud":
            self._ser.baudrate = 90000
            self._ser.write(b"\x00")
            self._ser.flush()
            time.sleep(0.001)
            self._ser.baudrate = 250000
        else:
            self._ser.break_condition = True
            time.sleep(0.0002)
            self._ser.break_condition = False
            time.sleep(0.00002)
        self._ser.write(build_frame(self._rgbm, self._step))
        self._ser.flush()

    def _run(self):
        while not self._stop.is_set():
            try:
                self._send()
            except (serial.SerialException, OSError) as error:
                print("DMX converter error:", error, flush=True)
                self.is_open = False
                return
            time.sleep(0.023)

    def close(self):
        self._stop.set()
        self._thread.join(timeout=1)
        if self.is_open:
            self._rgbm = (0, 0, 0, 0)                # lights off
            try:
                self._send()
            except (serial.SerialException, OSError):
                pass
        self.is_open = False
        self._ser.close()
