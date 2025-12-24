# 🎯 3D Model Generator - Photogrammetry Web Platform

A professional web platform that allows users worldwide to upload images and receive high-quality 3D models (USDZ) processed using Apple's RealityKit photogrammetry on your MacBook.

## 🌟 Features

- **Web Upload Interface**: Drag-and-drop file upload with image preview
- **Real-time Progress Tracking**: WebSocket-based live updates during processing
- **Multiple Model Variants**: Automatically generates 4 optimized versions (2MB, 2.5MB, 3MB, 3.5MB)
- **Queue Management**: Handles multiple concurrent requests efficiently
- **Professional UI**: Modern, responsive design with status tracking

## 📋 Requirements

### System Requirements
- **MacBook** with Apple Silicon (M1/M2/M3) or Intel Mac with macOS 12.0+
- **Xcode Command Line Tools** installed
- **USD Tools** (usdzip, usdcat) - part of Xcode
- **Python 3.8+**

### Check if you have required tools:
```bash
# Check Swift
swift --version

# Check USD tools
which usdzip
which usdcat

# If missing, install Xcode Command Line Tools:
xcode-select --install
```

## 🚀 Installation

### 1. Install Python Dependencies

```bash
cd /Users/mac/Desktop/finalapiradha

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Directory Structure

The server will automatically create these directories:
- `uploads/` - User uploaded images
- `processing/` - Temporary processing files
- `output/` - Generated 3D models

### 3. Make Swift Script Executable

```bash
chmod +x photogrammetry_script.swift
```

## ▶️ Running the Server

### Start the Flask Server

```bash
# Make sure you're in the project directory
cd /Users/mac/Desktop/finalapiradha

# Activate virtual environment
source venv/bin/activate

# Run the server
python3 app.py
```

The server will start on `http://0.0.0.0:5000`

### Access the Web Interface

1. **Local Access**: Open `http://localhost:5000` in your browser
2. **Network Access**: Find your Mac's IP address and share with others:
   ```bash
   ifconfig | grep "inet " | grep -v 127.0.0.1
   ```
   Then users can access: `http://YOUR_IP:5000`

### For External Access (Internet)

To allow users outside your network to access:

1. **Port Forwarding**: Configure your router to forward port 5000 to your Mac
2. **Dynamic DNS**: Use a service like DuckDNS or No-IP for a stable URL
3. **Reverse Proxy**: Use ngrok for quick testing:
   ```bash
   # Install ngrok
   brew install ngrok
   
   # Create tunnel
   ngrok http 5000
   ```

## 📖 Usage

### For Users

1. Visit the website
2. Click "Select Images" or drag-and-drop photos
3. Select 20-100 high-quality images of your object
4. Click "Generate 3D Model"
5. You'll be redirected to a status page showing real-time progress
6. Download your models when complete (4 size variants)

### Image Requirements

- **Count**: 20-100 images recommended
- **Resolution**: Minimum 1800px on longest side
- **Quality**: High resolution, good lighting, no blur
- **Coverage**: Capture object from all angles (360° around)
- **Formats**: JPG, PNG, HEIC, TIFF

## 🔧 Configuration

### Modify Processing Settings

Edit `photogrammetry_script.swift` to change:

```swift
let config = PhotogrammetryConfig(
    reconstructionDetail: .medium,  // .preview, .reduced, .medium, .full, .raw
    targetImageCount: 32,           // Images to use
    downscaleLongSide: 3200,        // Max resolution
    textureQualityInputJPEG: 90,    // JPEG quality (1-100)
    minLongSidePixels: 1800,        // Min image size
    ...
)
```

### Modify Output Sizes

Edit the `OptimizationVariant` array in `photogrammetry_script.swift`:

```swift
let variants: [OptimizationVariant] = [
    OptimizationVariant(name: "2MB", targetMB: 2.0, textureResolution: 896, jpegQuality: 70),
    // Add more variants...
]
```

### Change Server Port

Edit `app.py`:

```python
socketio.run(app, host='0.0.0.0', port=5000, debug=True)
```

## 📊 Monitoring

### View Server Logs

The server outputs detailed logs including:
- Upload events
- Processing stages
- Progress updates
- Errors and warnings

### Job Status

Check job status programmatically:
```bash
curl http://localhost:5000/api/job/JOB_ID_HERE
```

## 🛠️ Troubleshooting

### "PhotogrammetrySession.isSupported is false"
- Your Mac doesn't support photogrammetry
- Requires macOS 12+ with compatible hardware

### "USD tools not found"
```bash
# Install Xcode Command Line Tools
xcode-select --install

# Verify installation
xcode-select -p
```

### Port Already in Use
```bash
# Find process using port 5000
lsof -ti:5000

# Kill the process
kill -9 $(lsof -ti:5000)
```

### WebSocket Connection Failed
- Check firewall settings
- Ensure port 5000 is accessible
- Try disabling VPN/proxy

### Processing Stuck
- Check Mac isn't in sleep mode
- Ensure enough disk space (10GB+ free)
- Check Activity Monitor for hung processes

## 🔒 Security Considerations

**Important**: This is a development setup. For production:

1. **Add Authentication**: Implement user login/API keys
2. **File Validation**: Add virus scanning, file type verification
3. **Rate Limiting**: Prevent abuse with request limits
4. **HTTPS**: Use SSL certificates (Let's Encrypt)
5. **Resource Limits**: Limit concurrent jobs, file sizes
6. **Secret Key**: Change the Flask secret key in `app.py`

```python
app.config['SECRET_KEY'] = 'your-secure-random-key-here'
```

## 📁 File Structure

```
finalapiradha/
├── app.py                          # Flask server & API
├── photogrammetry_script.swift    # Photogrammetry processing
├── requirements.txt                # Python dependencies
├── templates/
│   ├── index.html                 # Upload page
│   └── status.html                # Progress page
├── static/
│   ├── css/
│   │   └── style.css              # Styling
│   └── js/
│       └── app.js                 # Frontend logic
├── uploads/                        # User images (auto-created)
├── processing/                     # Temp files (auto-created)
└── output/                         # Generated models (auto-created)
```

## 🎨 Customization

### Branding

1. Edit `templates/index.html` - Change titles and text
2. Edit `static/css/style.css` - Modify colors, fonts
3. Add your logo to `static/` and reference in HTML

### API Extensions

Add custom endpoints in `app.py`:

```python
@app.route('/api/custom')
def custom_endpoint():
    return jsonify({'status': 'ok'})
```

## 📈 Performance Tips

1. **Use SSD Storage**: Place `uploads/` and `output/` on fast storage
2. **Memory**: 16GB+ RAM recommended for large models
3. **Cooling**: Keep Mac well-ventilated during processing
4. **Power**: Keep plugged in during processing
5. **Background Processes**: Close unnecessary apps

## 🧪 Testing

### Test Upload
```bash
# Upload test images
curl -F "files[]=@image1.jpg" -F "files[]=@image2.jpg" \
  http://localhost:5000/api/upload
```

### Stress Test
- Upload multiple jobs simultaneously
- Monitor system resources in Activity Monitor
- Check for memory leaks during long runs

## 📝 License

This is a personal project. Adjust licensing as needed for your use case.

## 🤝 Support

For issues:
1. Check logs in terminal
2. Verify all dependencies installed
3. Test with fewer images first
4. Check disk space and permissions

## 🔄 Updates

To update the system:
```bash
# Update Python packages
pip install --upgrade -r requirements.txt

# Update Swift script
# Simply replace photogrammetry_script.swift with new version

# Restart server
# Stop with Ctrl+C, then: python3 app.py
```

## 💡 Tips

- **Test locally first** before exposing to internet
- **Start with small image sets** (10-15 images) for testing
- **Monitor first few jobs** to ensure everything works
- **Keep Mac from sleeping** during processing:
  ```bash
  caffeinate -i python3 app.py
  ```

---

Made with ❤️ using Apple RealityKit Photogrammetry
