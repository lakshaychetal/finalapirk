# Configuration file for Photogrammetry Web Service

# Server Configuration
SERVER_HOST = '0.0.0.0'  # Listen on all network interfaces
SERVER_PORT = 5000
DEBUG_MODE = True  # Set to False in production

# Upload Limits
MAX_UPLOAD_SIZE_MB = 500  # Maximum total upload size in MB
MAX_FILES_PER_UPLOAD = 200  # Maximum number of files per upload

# Processing Configuration
PHOTOGRAMMETRY_DETAIL = 'medium'  # Options: 'preview', 'reduced', 'medium', 'full', 'raw'
TARGET_IMAGE_COUNT = 32  # Number of images to use for processing
DOWNSCALE_LONG_SIDE = 3200  # Maximum resolution for input images
TEXTURE_QUALITY_JPEG = 90  # JPEG quality for textures (1-100)
MIN_LONG_SIDE_PIXELS = 1800  # Minimum image resolution
MAX_FILE_SIZE_PER_IMAGE_MB = 5  # Maximum size per image in MB

# Output Variants (Size-constrained models)
# Format: (name, target_mb, texture_resolution, jpeg_quality)
OUTPUT_VARIANTS = [
    ('2MB', 2.0, 896, 70),
    ('2.5MB', 2.5, 1024, 75),
    ('3MB', 3.0, 1152, 78),
    ('3.5MB', 3.5, 1280, 82),
]

# Cleanup Configuration
DELETE_UPLOADS_AFTER_PROCESSING = False  # Set to True to save disk space
DELETE_OLD_JOBS_AFTER_DAYS = 7  # Clean up jobs older than this

# Security (IMPORTANT: Change these in production!)
SECRET_KEY = 'change-this-to-a-random-secret-key-in-production'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'heic', 'heif', 'tif', 'tiff'}

# Rate Limiting (Optional - implement in app.py if needed)
MAX_CONCURRENT_JOBS = 3  # Maximum number of jobs processing at once
MAX_JOBS_PER_IP_PER_DAY = 10  # Limit jobs per IP address per day
