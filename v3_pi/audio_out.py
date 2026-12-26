"""Plays the GUI's audio with aplay on the Pi's AUX socket.
Offers the same play / stop / wait calls as sounddevice."""
import subprocess
import time
import numpy as np

DEVICE = "plughw:CARD=Headphones"    # run "aplay -L" to see other names
FILE = "/tmp/dmx_gui.raw"
_player = None


def stop():
    if _player and _player.poll() is None:
        _player.terminate()
        _player.wait()


def play(data, rate):
    global _player
    stop()
    data = np.asarray(data, dtype=np.float32)
    channels = 1 if data.ndim == 1 else data.shape[1]
    data.tofile(FILE)
    _player = subprocess.Popen(
        ["aplay", "-q", "-t", "raw", "-f", "FLOAT_LE", "-r", str(int(rate)),
         "-c", str(channels), "-D", DEVICE, FILE],
        stderr=subprocess.PIPE, text=True)
    time.sleep(0.15)                 # catch an output that fails to open
    if _player.poll() not in (None, 0):
        raise RuntimeError(_player.stderr.read().strip() or "aplay failed")


def wait():
    if _player:
        _player.wait()
