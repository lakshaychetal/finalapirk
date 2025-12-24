#!/bin/bash

# 🎯 First Time Setup - ngrok Authentication

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🚀 Photogrammetry Service - First Time Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📝 You need to configure ngrok (FREE - takes 2 minutes)"
echo ""
echo "Step 1: Sign up for ngrok (if you haven't already)"
echo "   👉 https://dashboard.ngrok.com/signup"
echo ""
echo "Step 2: Get your auth token"
echo "   👉 https://dashboard.ngrok.com/get-started/your-authtoken"
echo ""
echo "Step 3: Enter your token below"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Open signup page
read -p "Press Enter to open ngrok signup page..." 
open "https://dashboard.ngrok.com/signup" 2>/dev/null || echo "Please open: https://dashboard.ngrok.com/signup"

echo ""
echo "After signing up, copy your auth token and paste it below"
echo ""

# Prompt for auth token
read -p "Enter your ngrok auth token: " AUTH_TOKEN

if [ -z "$AUTH_TOKEN" ]; then
    echo "❌ No token provided. Exiting."
    exit 1
fi

# Configure ngrok
echo ""
echo "🔧 Configuring ngrok..."
ngrok config add-authtoken "$AUTH_TOKEN"

if [ $? -eq 0 ]; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "✅ SUCCESS! ngrok is configured"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "🚀 Ready to deploy!"
    echo ""
    read -p "Deploy now? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "🚀 Launching deployment..."
        sleep 1
        ./deploy_with_ngrok.sh
    else
        echo ""
        echo "💡 When you're ready to deploy, run:"
        echo "   ./deploy_with_ngrok.sh"
        echo ""
    fi
else
    echo "❌ Failed to configure ngrok"
    echo "Please try again or check: https://dashboard.ngrok.com/get-started/setup"
fi
