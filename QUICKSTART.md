# 🚀 Quick Start Guide

Get your 3D Model Generator up and running in 5 minutes!

## Step 1: Verify System Requirements

Run the verification script to check if everything is ready:

```bash
cd /Users/mac/Desktop/finalapiradha
python3 verify_setup.py
```

This will check:
- ✅ Python 3.8+
- ✅ Swift compiler
- ✅ USD tools (usdzip, usdcat)
- ✅ Photogrammetry support
- ✅ Required files

## Step 2: Install Dependencies

If the verification passes, install Python packages:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

## Step 3: Start the Server

### Easy Way (Recommended)
```bash
./start_server.sh
```

### Manual Way
```bash
source venv/bin/activate
python3 app.py
```

## Step 4: Access the Web Interface

The server will display URLs like:

```
Local Access:   http://localhost:5000
Network Access: http://192.168.1.100:5000
```

- **Local**: Open on your Mac
- **Network**: Share this with others on your network

## Step 5: Test with Sample Images

1. Visit the web interface
2. Upload 20-50 images of an object
3. Click "Generate 3D Model"
4. Watch the progress in real-time
5. Download your USDZ models!

---

## 📱 Accessing from Other Devices

### Same WiFi Network
Anyone on your network can access using your Mac's IP:
```
http://YOUR_MAC_IP:5000
```

Find your IP:
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
```

### Over the Internet

**Option 1: ngrok (Quick Testing)**
```bash
# Install ngrok
brew install ngrok

# Start tunnel
ngrok http 5000
```

You'll get a public URL like: `https://abc123.ngrok.io`

**Option 2: Port Forwarding (Permanent)**
1. Find your Mac's local IP
2. Configure router to forward port 5000 to your Mac
3. Use your public IP or setup Dynamic DNS
4. Access via: `http://YOUR_PUBLIC_IP:5000`

---

## 🛑 Troubleshooting

### Can't Connect?
```bash
# Check if server is running
lsof -i :5000

# Check firewall
# System Preferences → Security & Privacy → Firewall
```

### Photogrammetry Not Supported?
- Requires macOS 12+ (Monterey or newer)
- Requires Apple Silicon or recent Intel Mac
- Check: System Preferences → About This Mac

### Swift Errors?
```bash
# Install/update Xcode Command Line Tools
xcode-select --install

# Verify
xcode-select -p
swift --version
```

### Port Already in Use?
```bash
# Kill existing process
kill -9 $(lsof -ti:5000)
```

---

## 📊 Monitor Processing

### View Logs
The terminal will show:
- Upload events
- Processing stages  
- Progress percentages
- Generated file sizes

### Check Job Status
```bash
# Replace JOB_ID with actual ID
curl http://localhost:5000/api/job/JOB_ID
```

---

## 🎯 Tips for Best Results

### Image Capture
- **Quantity**: 30-80 images ideal
- **Quality**: High resolution (2000px+)
- **Coverage**: 360° around object, multiple heights
- **Lighting**: Consistent, avoid shadows
- **Focus**: Sharp, no blur
- **Background**: Simple, contrasting with object

### Processing Time
- **20 images**: ~5-10 minutes
- **50 images**: ~10-20 minutes  
- **100 images**: ~20-40 minutes

Times vary based on:
- Mac hardware (M1/M2 faster)
- Image resolution
- Object complexity

### Keep Mac Active
```bash
# Prevent sleep during processing
caffeinate -i python3 app.py
```

Or adjust settings:
System Preferences → Battery → Prevent Mac from sleeping

---

## 🔒 Production Checklist

Before exposing to the internet:

- [ ] Change `SECRET_KEY` in `app.py`
- [ ] Set `DEBUG_MODE = False` in `config.py`
- [ ] Add authentication/API keys
- [ ] Setup HTTPS (Let's Encrypt)
- [ ] Configure rate limiting
- [ ] Add file validation/scanning
- [ ] Setup monitoring/alerts
- [ ] Regular backups of `output/` folder
- [ ] Monitor disk space
- [ ] Setup log rotation

---

## 📞 Need Help?

1. **Check logs** - Terminal output shows detailed info
2. **Run verification** - `python3 verify_setup.py`
3. **Test locally first** - Use localhost before network access
4. **Start small** - Test with 10-15 images first

---

## 🎉 Success!

Once you see models downloading, you're all set!

Share your Mac's network URL with anyone who needs to generate 3D models.

**Enjoy creating amazing 3D content! 🚀**
