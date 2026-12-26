#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "=== iykyk macOS Builder (v1.8) ==="

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 is not installed. Install Python 3.12 from https://www.python.org/downloads/macos/ first."
  exit 1
fi

if [ ! -d ".venv" ]; then
  echo "[1/5] Creating virtual environment..."
  python3 -m venv .venv
fi

source .venv/bin/activate

echo "[2/5] Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements_mac.txt

echo "[3/5] Building iykyk.app with PyInstaller..."
pyinstaller --noconfirm --onedir --windowed \
  --name "iykyk" \
  --collect-all adbutils \
  "iykyk_mac_v1.8.py"

echo "[4/5] Packing encrypted assets.dat..."
python pack_assets.py "dist/iykyk.app/Contents/MacOS/assets.dat"
if [ -d "dist/iykyk" ]; then
  cp "dist/iykyk.app/Contents/MacOS/assets.dat" "dist/iykyk/assets.dat"
fi
codesign --force --deep --sign - "dist/iykyk.app"

echo "[5/5] Creating dist/iykyk_mac_v1.8.zip..."
cd dist
rm -f iykyk_mac_v1.8.zip
ditto -c -k --sequesterRsrc --keepParent "iykyk.app" "iykyk_mac_v1.8.zip"
cd ..

echo ""
echo "[DONE] Built successfully:"
echo "  App: dist/iykyk.app"
echo "  Zip: dist/iykyk_mac_v1.8.zip"
echo ""
echo "First launch on macOS: right-click iykyk.app -> Open -> Open."
