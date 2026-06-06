#!/bin/bash
# macOS build script for 5G NR Link Budget Calculator

echo "=========================================="
echo "  macOS App Builder"
echo "=========================================="
echo ""

# --- Python interpreter selection ---
# Prefer: local venv > activated venv > homebrew python3.14 > python3
if [ -f "./.venv/bin/python3" ]; then
    PYTHON_CMD="./.venv/bin/python3"
elif [ -n "${VIRTUAL_ENV}" ] && [ -f "${VIRTUAL_ENV}/bin/python3" ]; then
    PYTHON_CMD="${VIRTUAL_ENV}/bin/python3"
elif command -v /opt/homebrew/bin/python3.14 &>/dev/null; then
    PYTHON_CMD="/opt/homebrew/bin/python3.14"
elif command -v python3.14 &>/dev/null; then
    PYTHON_CMD="python3.14"
else
    PYTHON_CMD="python3"
fi

PYTHON_VERSION=$(${PYTHON_CMD} --version 2>&1)
echo "Using Python: ${PYTHON_CMD} (${PYTHON_VERSION})"
echo ""

# Warn if using old system Python (< 3.12)
PY_MAJOR=$(${PYTHON_CMD} -c "import sys; print(sys.version_info.major)")
PY_MINOR=$(${PYTHON_CMD} -c "import sys; print(sys.version_info.minor)")
if [ "${PY_MAJOR}" -lt 3 ] || ([ "${PY_MAJOR}" -eq 3 ] && [ "${PY_MINOR}" -lt 12 ]); then
    echo "WARNING: You are using Python ${PY_MAJOR}.${PY_MINOR}"
    echo "  Recommended: Python 3.12+ (e.g. Homebrew python@3.14)"
    echo "  Older Python may cause UI rendering issues in the bundled app."
    echo ""
    read -p "Press Enter to continue anyway, or Ctrl+C to abort..."
    echo ""
fi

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

${PYTHON_CMD} -m PyInstaller nr_link_budget.py \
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
