#!/bin/bash
# install.sh — One-command installer for Linux/Mac

set -e

echo ""
echo "████████████████████████████████████████"
echo "     RAHUL-CLI INSTALLER v2.0"
echo "████████████████████████████████████████"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python3 not found. Install Python 3.8+ first${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(sys.version_info.minor)')
if [ "$PYTHON_VERSION" -lt 8 ]; then
    echo -e "${RED}✗ Python 3.8+ required${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python3 found${NC}"

# Install pip if needed
python3 -m ensurepip --upgrade 2>/dev/null || true

# Install dependencies
echo -e "${CYAN}📦 Installing dependencies...${NC}"
pip3 install -r requirements.txt --quiet

# Create rahul command
echo -e "${CYAN}🔧 Setting up 'rahul' command...${NC}"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Create launcher script
cat > /tmp/rahul_launcher << EOF
#!/bin/bash
cd "$SCRIPT_DIR"
python3 rahul.py "\$@"
EOF

# Install to /usr/local/bin (try with sudo if needed)
if cp /tmp/rahul_launcher /usr/local/bin/rahul 2>/dev/null; then
    chmod +x /usr/local/bin/rahul
    echo -e "${GREEN}✓ Installed to /usr/local/bin/rahul${NC}"
elif sudo cp /tmp/rahul_launcher /usr/local/bin/rahul 2>/dev/null; then
    sudo chmod +x /usr/local/bin/rahul
    echo -e "${GREEN}✓ Installed with sudo${NC}"
else
    # Fallback: add to PATH via .bashrc
    echo "alias rahul='python3 $SCRIPT_DIR/rahul.py'" >> ~/.bashrc
    echo "alias Rahul='python3 $SCRIPT_DIR/rahul.py'" >> ~/.bashrc
    source ~/.bashrc 2>/dev/null || true
    echo -e "${GREEN}✓ Alias added to ~/.bashrc${NC}"
fi

# Add 'Rahul' (capital R) alias too
echo "alias Rahul='rahul'" >> ~/.bashrc 2>/dev/null || true

# Create config directory
mkdir -p ~/.rahul-cli/{sessions,logs,agents/tasks,improvements,targets,plugins}

echo ""
echo -e "${GREEN}████████████████████████████████████████${NC}"
echo -e "${GREEN}     ✓ RAHUL-CLI INSTALLED!${NC}"
echo -e "${GREEN}████████████████████████████████████████${NC}"
echo ""
echo -e "  Run: ${CYAN}rahul${NC} or ${CYAN}Rahul${NC} to start"
echo ""
echo -e "  First step: ${CYAN}rahul → /api add groq YOUR_KEY${NC}"
echo -e "  Free API:   ${CYAN}https://console.groq.com${NC}"
echo ""