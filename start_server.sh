#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}🎯 3D Model Generator - Server Startup${NC}"
echo ""

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo -e "${RED}Error: app.py not found. Please run this script from the project directory.${NC}"
    exit 1
fi

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python found${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${BLUE}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${BLUE}Activating virtual environment...${NC}"
source venv/bin/activate

# Check if requirements are installed
if [ ! -f "venv/.installed" ]; then
    echo -e "${BLUE}Installing dependencies...${NC}"
    pip install -r requirements.txt
    touch venv/.installed
    echo -e "${GREEN}✓ Dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Dependencies already installed${NC}"
fi

# Check Swift
if ! command -v swift &> /dev/null; then
    echo -e "${RED}Error: Swift is not installed. Install Xcode Command Line Tools:${NC}"
    echo "xcode-select --install"
    exit 1
fi

echo -e "${GREEN}✓ Swift found${NC}"

# Check USD tools
if ! command -v usdzip &> /dev/null; then
    echo -e "${RED}Warning: usdzip not found. This is required for model optimization.${NC}"
    echo "Make sure Xcode Command Line Tools are properly installed."
fi

# Get local IP
LOCAL_IP=$(ifconfig | grep "inet " | grep -v 127.0.0.1 | awk '{print $2}' | head -n 1)

echo ""
echo -e "${GREEN}=== Server Starting ===${NC}"
echo ""
echo -e "Local Access:   ${BLUE}http://localhost:5000${NC}"
echo -e "Network Access: ${BLUE}http://${LOCAL_IP}:5000${NC}"
echo ""
echo -e "Press ${RED}Ctrl+C${NC} to stop the server"
echo ""

# Start the server with caffeinate to prevent sleep
caffeinate -i python3 app.py
