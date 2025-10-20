#!/usr/bin/env bash
# ver 20251020050703.2
# Setup and launch script for Project Index Bundle
#
# VERSION HISTORY:
# 20251020050703.2 - Initial version with environment setup, scan, ETL, and dashboard launch

set -e

echo "================================================"
echo "Project Index Bundle - Setup & Launch"
echo "================================================"
echo ""

# ==================== Configuration ====================

# Set environment variables with defaults
export PROJSCAN_ROOTS="${PROJSCAN_ROOTS:-$HOME/Projects:$HOME/Documents/Code:$HOME/Desktop/Work:$HOME}"
export PROJSCAN_INDEX_DIR="${PROJSCAN_INDEX_DIR:-$HOME/Projects/_INDEX}"

echo "Configuration:"
echo "  PROJSCAN_ROOTS: $PROJSCAN_ROOTS"
echo "  PROJSCAN_INDEX_DIR: $PROJSCAN_INDEX_DIR"
echo ""

# ==================== Prerequisites ====================

echo "Checking prerequisites..."

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found"
    exit 1
fi
echo "✅ Python 3: $(python3 --version)"

# Check for pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not found"
    exit 1
fi
echo "✅ pip3 found"

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip3 install -q streamlit pandas 2>/dev/null || {
    echo "⚠️  Some packages may already be installed"
}

# Note: sqlite3 is built into Python
echo "✅ Dependencies ready"
echo ""

# ==================== Create directory ====================

mkdir -p "$PROJSCAN_INDEX_DIR"
cd "$PROJSCAN_INDEX_DIR"

echo "Working directory: $(pwd)"
echo ""

# ==================== Run scan ====================

if [[ -f "$PROJSCAN_INDEX_DIR/projscan.zsh" ]]; then
    echo "================================================"
    echo "Running project scan..."
    echo "================================================"
    zsh "$PROJSCAN_INDEX_DIR/projscan.zsh"
    echo ""
else
    echo "⚠️  projscan.zsh not found, skipping scan"
    echo ""
fi

# ==================== Run ETL ====================

if [[ -f "$PROJSCAN_INDEX_DIR/etl.py" ]]; then
    echo "================================================"
    echo "Running ETL (CSV to Database)..."
    echo "================================================"
    python3 "$PROJSCAN_INDEX_DIR/etl.py"
    echo ""
else
    echo "⚠️  etl.py not found, skipping ETL"
    echo ""
fi

# ==================== Launch Dashboard ====================

echo "================================================"
echo "Launch Options"
echo "================================================"
echo ""
echo "1. View data in terminal (README.md)"
echo "2. Launch Streamlit dashboard (web UI)"
echo "3. Just scan and ETL (done)"
echo ""
read -p "Choose option [1-3]: " choice

case $choice in
    1)
        if [[ -f "$PROJSCAN_INDEX_DIR/README.md" ]]; then
            cat "$PROJSCAN_INDEX_DIR/README.md"
        else
            echo "⚠️  README.md not found"
        fi
        ;;
    2)
        if [[ -f "$PROJSCAN_INDEX_DIR/streamlit_app.py" ]]; then
            echo ""
            echo "🚀 Launching Streamlit dashboard..."
            echo "   Press Ctrl+C to stop"
            echo ""
            streamlit run "$PROJSCAN_INDEX_DIR/streamlit_app.py"
        else
            echo "❌ streamlit_app.py not found"
            exit 1
        fi
        ;;
    3)
        echo "✅ Setup complete!"
        echo ""
        echo "To launch dashboard later, run:"
        echo "  streamlit run $PROJSCAN_INDEX_DIR/streamlit_app.py"
        ;;
    *)
        echo "Invalid option"
        exit 1
        ;;
esac

