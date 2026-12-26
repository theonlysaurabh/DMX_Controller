#!/bin/bash
# Run once:  bash setup_pi.sh
set -e
cd "$(dirname "$(readlink -f "$0")")"
sudo apt update
sudo apt install -y python3-venv python3-tk libportaudio2
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cat > "$HOME/Desktop/DMX-Controller.desktop" <<END
[Desktop Entry]
Type=Application
Name=DMX Music Light Controller
Exec=$PWD/.venv/bin/python $PWD/gui.py
Path=$PWD
Terminal=false
END
chmod +x "$HOME/Desktop/DMX-Controller.desktop"
echo "Done. Double-click the DMX icon on the desktop."
