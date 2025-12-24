#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║       🛑 Stopping Photogrammetry Service                 ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# Stop Flask
if [ -f .flask.pid ]; then
    PID=$(cat .flask.pid)
    if ps -p $PID > /dev/null 2>&1; then
        kill $PID 2>/dev/null
        echo -e "${GREEN}✅ Stopped Flask server (PID: $PID)${NC}"
    else
        echo -e "${RED}⚠️  Flask process not running${NC}"
    fi
    rm .flask.pid
else
    # Fallback: kill by port
    lsof -ti:5001 | xargs kill -9 2>/dev/null && echo -e "${GREEN}✅ Stopped Flask on port 5001${NC}" || true
fi

# Stop ngrok
if [ -f .ngrok.pid ]; then
    PID=$(cat .ngrok.pid)
    if ps -p $PID > /dev/null 2>&1; then
        kill $PID 2>/dev/null
        echo -e "${GREEN}✅ Stopped ngrok (PID: $PID)${NC}"
    else
        echo -e "${RED}⚠️  ngrok process not running${NC}"
    fi
    rm .ngrok.pid
else
    # Fallback: kill by name
    pkill -f "ngrok http 5001" 2>/dev/null && echo -e "${GREEN}✅ Stopped ngrok${NC}" || true
fi

echo ""
echo -e "${GREEN}✅ All services stopped successfully!${NC}"
echo ""
