#!/bin/bash

# 🚀 Deploy Photogrammetry Service with ngrok
# This script starts the Flask server and exposes it via ngrok

echo "🚀 Photogrammetry Service - ngrok Deployment"
echo "=============================================="
echo ""

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo "❌ ngrok is not installed!"
    echo "📦 Installing ngrok..."
    brew install ngrok/ngrok/ngrok
fi

# Check if ngrok auth token is configured
echo "🔐 Checking ngrok authentication..."
if ! ngrok config check &> /dev/null; then
    echo ""
    echo "⚠️  ngrok auth token not configured!"
    echo ""
    echo "📝 Steps to set up ngrok (FREE):"
    echo "   1. Go to: https://dashboard.ngrok.com/signup"
    echo "   2. Sign up for a free account"
    echo "   3. Copy your auth token from: https://dashboard.ngrok.com/get-started/your-authtoken"
    echo "   4. Run: ngrok config add-authtoken YOUR_TOKEN_HERE"
    echo ""
    read -p "Press Enter once you've configured ngrok (or Ctrl+C to exit)..."
fi

echo ""
echo "✅ ngrok is ready!"
echo ""

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

echo "📂 Working directory: $DIR"
echo ""

# Check if Python server is already running
if lsof -Pi :5001 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 5001 is already in use!"
    echo "🔄 Stopping existing server..."
    lsof -ti:5001 | xargs kill -9 2>/dev/null
    sleep 2
fi

# Start Flask server in background
echo "🌐 Starting Flask server on port 5001..."
python3 app.py > server.log 2>&1 &
SERVER_PID=$!

# Wait for server to start
echo "⏳ Waiting for server to initialize..."
sleep 5

# Check if server is running
if ! kill -0 $SERVER_PID 2>/dev/null; then
    echo "❌ Flask server failed to start!"
    echo "📋 Check server.log for details:"
    tail -20 server.log
    exit 1
fi

echo "✅ Flask server started (PID: $SERVER_PID)"
echo ""

# Start ngrok tunnel
echo "🌍 Starting ngrok tunnel..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Start ngrok and save PID
ngrok http 5001 --log=stdout --log-level=info > ngrok.log 2>&1 &
NGROK_PID=$!

# Wait for ngrok to initialize
sleep 3

# Get the public URL from ngrok API
echo "🔍 Getting ngrok public URL..."
PUBLIC_URL=$(curl -s http://localhost:4040/api/tunnels | grep -o '"public_url":"[^"]*' | grep -o 'https://[^"]*' | head -1)

if [ -z "$PUBLIC_URL" ]; then
    echo "⚠️  Could not automatically detect ngrok URL"
    echo "📋 Check ngrok web interface at: http://localhost:4040"
else
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ DEPLOYMENT SUCCESSFUL!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "🌐 Your service is now PUBLIC at:"
    echo ""
    echo "   $PUBLIC_URL"
    echo ""
    echo "📊 ngrok Dashboard: http://localhost:4040"
    echo "📂 Local URL: http://localhost:5001"
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "📋 Share this URL with others to use your service!"
    echo ""
fi

# Save PIDs to file for easy cleanup
echo "$SERVER_PID" > .server.pid
echo "$NGROK_PID" > .ngrok.pid

echo "💡 Tips:"
echo "   • Keep this terminal open"
echo "   • View logs: tail -f server.log"
echo "   • View traffic: http://localhost:4040"
echo "   • Stop servers: ./stop_deployment.sh"
echo ""
echo "Press Ctrl+C to stop both servers"
echo ""

# Trap SIGINT and SIGTERM to cleanup
trap cleanup EXIT

cleanup() {
    echo ""
    echo "🛑 Shutting down..."
    kill $SERVER_PID 2>/dev/null
    kill $NGROK_PID 2>/dev/null
    rm -f .server.pid .ngrok.pid
    echo "✅ Stopped!"
}

# Keep script running
wait
