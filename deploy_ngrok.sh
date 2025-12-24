#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   🚀 Photogrammetry Service - Deployment with ngrok     ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""

# 1. Check Prerequisites
echo -e "${YELLOW}📋 Checking prerequisites...${NC}"

# Check Python
if command -v python3 &> /dev/null; then
    echo -e "${GREEN}✅ Python 3 installed${NC}"
else
    echo -e "${RED}❌ Python 3 not found${NC}"
    exit 1
fi

# Check Swift
if command -v swift &> /dev/null; then
    echo -e "${GREEN}✅ Swift installed${NC}"
else
    echo -e "${RED}❌ Swift not found${NC}"
    exit 1
fi

# Check Blender
if [ -f "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
    echo -e "${GREEN}✅ Blender installed${NC}"
elif command -v blender &> /dev/null; then
    echo -e "${GREEN}✅ Blender installed${NC}"
else
    echo -e "${YELLOW}⚠️  Blender not found - GLB conversion will be disabled${NC}"
fi

# Check ngrok
if command -v ngrok &> /dev/null; then
    echo -e "${GREEN}✅ ngrok installed${NC}"
else
    echo -e "${YELLOW}⚠️  ngrok not found${NC}"
    echo -e "${YELLOW}   Installing ngrok...${NC}"
    brew install ngrok
fi

echo ""

# 2. Install Python dependencies
echo -e "${YELLOW}📦 Installing Python dependencies...${NC}"
pip3 install -q flask flask-socketio 2>&1 | grep -v "already satisfied" || true
echo -e "${GREEN}✅ Dependencies installed${NC}"
echo ""

# 3. Check ngrok auth
echo -e "${YELLOW}🔑 Checking ngrok authentication...${NC}"
if ngrok config check &> /dev/null; then
    echo -e "${GREEN}✅ ngrok is authenticated${NC}"
else
    echo -e "${YELLOW}⚠️  ngrok not authenticated${NC}"
    echo -e "${YELLOW}   Please sign up at https://ngrok.com and get your authtoken${NC}"
    echo -e "${YELLOW}   Then run: ngrok config add-authtoken YOUR_TOKEN${NC}"
    read -p "   Press Enter after setting up ngrok auth token..."
fi

echo ""

# 4. Kill any existing processes on port 5001
echo -e "${YELLOW}🧹 Cleaning up existing processes...${NC}"
lsof -ti:5001 | xargs kill -9 2>/dev/null && echo -e "${GREEN}✅ Cleaned up port 5001${NC}" || echo -e "${GREEN}✅ Port 5001 is free${NC}"
pkill -f "ngrok http 5001" 2>/dev/null && echo -e "${GREEN}✅ Stopped existing ngrok${NC}" || true
echo ""

# 5. Start Flask server in background
echo -e "${YELLOW}🌐 Starting Flask server...${NC}"
python3 app.py > server.log 2>&1 &
FLASK_PID=$!
echo -e "${GREEN}✅ Flask server started (PID: $FLASK_PID)${NC}"
echo -e "${GREEN}   Logs: server.log${NC}"

# Wait for Flask to start
echo -e "${YELLOW}⏳ Waiting for Flask to start...${NC}"
sleep 3

# Check if Flask is running
if kill -0 $FLASK_PID 2>/dev/null; then
    echo -e "${GREEN}✅ Flask server is running${NC}"
else
    echo -e "${RED}❌ Flask server failed to start${NC}"
    echo -e "${RED}   Check server.log for errors${NC}"
    exit 1
fi

echo ""

# 6. Start ngrok
echo -e "${YELLOW}🌍 Starting ngrok tunnel...${NC}"
ngrok http 5001 --log=stdout > ngrok.log 2>&1 &
NGROK_PID=$!
echo -e "${GREEN}✅ ngrok started (PID: $NGROK_PID)${NC}"

# Wait for ngrok to start
sleep 3

# Get ngrok URL
echo -e "${YELLOW}🔍 Retrieving public URL...${NC}"
NGROK_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"https://[^"]*' | head -1 | cut -d'"' -f4)

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║              🎉 DEPLOYMENT SUCCESSFUL! 🎉                 ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}📱 Your service is now live and accessible:${NC}"
echo ""
echo -e "${YELLOW}   Local URL:${NC}  http://localhost:5001"
if [ ! -z "$NGROK_URL" ]; then
    echo -e "${YELLOW}   Public URL:${NC} $NGROK_URL"
    echo ""
    echo -e "${GREEN}🌐 Share this URL with anyone to use your service!${NC}"
else
    echo -e "${RED}   ⚠️  Could not retrieve ngrok URL${NC}"
    echo -e "${YELLOW}   Check ngrok dashboard at: http://localhost:4040${NC}"
fi

echo ""
echo -e "${BLUE}📊 Service Information:${NC}"
echo -e "   Flask PID: $FLASK_PID"
echo -e "   ngrok PID: $NGROK_PID"
echo -e "   Flask logs: server.log"
echo -e "   ngrok logs: ngrok.log"
echo ""
echo -e "${YELLOW}🎯 Next Steps:${NC}"
echo -e "   1. Open the Public URL in your browser"
echo -e "   2. Upload 20-100 photos of an object"
echo -e "   3. Wait 5-20 minutes for processing"
echo -e "   4. Download your 3D models (USDZ + GLB)"
echo ""
echo -e "${YELLOW}🛑 To stop the service:${NC}"
echo -e "   Run: ${GREEN}./stop_deployment.sh${NC}"
echo -e "   Or:  ${GREEN}kill $FLASK_PID $NGROK_PID${NC}"
echo ""
echo -e "${YELLOW}📈 Monitor:${NC}"
echo -e "   Flask logs:  ${GREEN}tail -f server.log${NC}"
echo -e "   ngrok dashboard: ${GREEN}http://localhost:4040${NC}"
echo ""
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo ""

# Save PIDs for easy stopping
echo "$FLASK_PID" > .flask.pid
echo "$NGROK_PID" > .ngrok.pid

echo -e "${GREEN}✨ Press Ctrl+C to stop (or use stop_deployment.sh)${NC}"
echo ""

# Keep script running
wait
