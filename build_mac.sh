#!/bin/bash
# macOS build script for 5G NR Link Budget Calculator

echo "=========================================="
echo "  macOS App Builder"
echo "=========================================="
echo ""

# Check if paimon.png exists
if [ ! -f "assets/paimon.png" ]; then
    echo "ERROR: assets/paimon.png not found!"
    echo "Please place your cropped Paimon image at:"
    echo "  $(pwd)/assets/paimon.png"
    exit 1
fi

echo "Found assets/paimon.png - OK"
echo ""

# Clean old builds
rm -f NR_LinkBudget.spec
rm -rf build dist

echo "Starting PyInstaller build..."
echo "This may take 3-5 minutes..."
echo ""

python3 -m PyInstaller nr_link_budget.py \
  --name="NR_LinkBudget" \
  --windowed \
  --add-data "assets:assets" \
  --hidden-import=PIL._tkinter_finder \
  --hidden-import=matplotlib.backends.backend_tkagg \
  --clean

if [ $? -ne 0 ]; then
    echo ""
    echo "BUILD FAILED!"
    exit 1
fi

echo ""
echo "=========================================="
echo "  BUILD SUCCESS!"
echo "=========================================="
echo ""
echo "Output: $(pwd)/dist/NR_LinkBudget.app"
echo ""
echo "To use:"
echo "  1. Open Finder -> dist/"
echo "  2. Right-click NR_LinkBudget.app -> Open"
echo "  3. If macOS warns about unidentified developer:"
echo "     System Settings -> Privacy & Security -> Open Anyway"
echo ""
echo "To create DMG for distribution:"
echo "  hdiutil create -srcfolder dist/NR_LinkBudget.app NR_LinkBudget.dmg"
echo ""
