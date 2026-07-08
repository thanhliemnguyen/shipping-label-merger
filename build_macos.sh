#!/bin/bash
# ============================================================
# Build script for macOS - Ghép Nhãn Vận Chuyển
# Creates: .app bundle + .dmg installer
# Run on: macOS only
# ============================================================

set -e

APP_NAME="Ghép Nhãn Vận Chuyển"
DMG_NAME="GhepNhanVanChuyen-macOS"
VERSION="1.0.0"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "======================================"
echo " Building: $APP_NAME v$VERSION (macOS)"
echo "======================================"

# Step 1: Create/activate venv
echo ""
echo "[1/5] Setting up virtual environment..."
if [ ! -d "build_venv" ]; then
    python3 -m venv build_venv
fi
source build_venv/bin/activate

# Step 2: Install dependencies
echo "[2/5] Installing dependencies..."
pip install --quiet --index-url https://pypi.org/simple/ \
    Flask Pillow reportlab PyMuPDF numpy pyinstaller

# Step 3: Build with PyInstaller
echo "[3/5] Building executable with PyInstaller..."
pyinstaller label_merger.spec --clean --noconfirm

echo "[4/5] .app bundle created at: dist/$APP_NAME.app"

# Step 4: Create DMG
echo "[5/5] Creating DMG installer..."
DMG_DIR="dist/dmg"
rm -rf "$DMG_DIR"
mkdir -p "$DMG_DIR"

# Copy .app to dmg staging area
cp -R "dist/$APP_NAME.app" "$DMG_DIR/"

# Create symlink to Applications
ln -sf /Applications "$DMG_DIR/Applications"

# Create DMG
DMG_PATH="dist/$DMG_NAME-$VERSION.dmg"
rm -f "$DMG_PATH"
hdiutil create -volname "$APP_NAME" \
    -srcfolder "$DMG_DIR" \
    -ov -format UDZO \
    "$DMG_PATH"

# Cleanup staging
rm -rf "$DMG_DIR"

echo ""
echo "======================================"
echo " BUILD COMPLETE!"
echo "======================================"
echo ""
echo " .app bundle: dist/$APP_NAME.app"
echo " DMG installer: $DMG_PATH"
echo ""
echo " Gửi file .dmg cho người dùng macOS."
echo " Họ mở DMG, kéo app vào Applications, double-click để chạy."
echo "======================================"
