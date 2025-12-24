#!/usr/bin/env python3
"""
Video Frame Extraction with EXIF Injection
Converts video files to images suitable for photogrammetry
Uses exiftool for complete Apple metadata injection
"""

import cv2
import logging
import json
import math
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image
import subprocess
import numpy as np

try:  # Optional dependency for EXIF preservation
    import piexif  # type: ignore
except ImportError:  # pragma: no cover - optional
    piexif = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VideoFrameExtractor:
    """Extract frames from video and add camera EXIF metadata using exiftool"""
    
    # iPhone camera specifications
    IPHONE_CAMERAS = {
        "iPhone 14 Pro": {
            "focal_length": "6.86",
            "focal_length_35mm": "24",
            "f_number": "1.78",
            "lens_model": "iPhone 14 Pro back camera 6.86mm f/1.78",
        },
        "iPhone 13 Pro": {
            "focal_length": "5.7",
            "focal_length_35mm": "26",
            "f_number": "1.5",
            "lens_model": "iPhone 13 Pro back camera 5.7mm f/1.5",
        },
        "iPhone 12 Pro": {
            "focal_length": "4.2",
            "focal_length_35mm": "26",
            "f_number": "1.6",
            "lens_model": "iPhone 12 Pro back camera 4.2mm f/1.6",
        }
    }
    
    def __init__(self, camera_model: str = "iPhone 14 Pro", use_exiftool: bool = True):
        """Initialize with specific iPhone camera model"""
        self.camera_specs = self.IPHONE_CAMERAS.get(
            camera_model, 
            self.IPHONE_CAMERAS["iPhone 14 Pro"]
        )
        self.camera_model = camera_model
        self.use_exiftool = use_exiftool and self._check_exiftool()
        self.quality_thresholds = {
            'sharpness': 80.0,            # Variance of Laplacian
            'brightness': (40.0, 220.0),  # Acceptable HSV value range
            'saturation': 22.0,           # Average HSV saturation
            'contrast': 25.0              # Pixel std deviation
        }
        self._clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        
        if not self.use_exiftool:
            logger.warning("⚠️ exiftool not found! Will try piexif (less reliable)")
            logger.warning("   Install exiftool: brew install exiftool")
    
    @staticmethod
    def _check_exiftool() -> bool:
        """Check if exiftool is available"""
        try:
            result = subprocess.run(['exiftool', '-ver'], 
                                  capture_output=True, 
                                  check=True,
                                  timeout=5)
            version = result.stdout.decode().strip()
            logger.info(f"✅ exiftool found (version {version})")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            return False
    
    def extract_frames(self, 
                      video_path: str, 
                      output_folder: str, 
                      target_frames: int = 150,
                      quality: int = 98) -> Dict:
        """
        Extract frames from video with intelligent sampling - HIGH QUALITY MODE
        
        Args:
            video_path: Path to input video
            output_folder: Where to save extracted frames
            target_frames: Number of frames to extract (default 150 - UPGRADED for better coverage)
            quality: JPEG quality (default 98 - UPGRADED for maximum quality)
            
        Returns:
            Dictionary with extraction results
        """
        logger.info(f"🎬 Processing video: {video_path}")
        
        # Open video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video: {video_path}")
        
        # Get video properties
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        duration = total_frames / fps if fps > 0 else 0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        logger.info(f"📊 Video stats: {total_frames} frames, {fps:.2f} FPS, {duration:.2f}s, {width}x{height}")
        
        effective_target_frames = self._determine_target_frame_count(
            duration=duration,
            fps=fps,
            requested_target=target_frames
        )
        logger.info(f"🎯 Effective target frames: {effective_target_frames}")

        # Calculate frame sampling interval
        if total_frames <= effective_target_frames:
            frame_interval = 1
            num_frames = total_frames
        else:
            frame_interval = total_frames / effective_target_frames
            num_frames = effective_target_frames
        
        logger.info(f"📸 Extracting {num_frames} frames (every {frame_interval:.2f} frames)")
        
        # Create output folder
        output_path = Path(output_folder)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Extract frames
        extracted_frames = []
        frame_count = 0
        saved_count = 0
        skipped_due_to_quality = 0
        metrics_history: List[Dict[str, float]] = []
        quality_scores: List[float] = []
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            
            # Check if this frame should be saved
            if frame_count >= saved_count * frame_interval:
                enhanced_frame = self._enhance_frame_colors(frame)
                metrics = self._compute_quality_metrics(enhanced_frame)
                score = self._frame_quality_score(metrics)
                keep_frame = self._frame_meets_quality_requirements(
                    metrics=metrics,
                    score=score,
                    saved_count=saved_count,
                    target_frames=effective_target_frames,
                    total_frames=total_frames,
                    current_frame_index=frame_count
                )

                if not keep_frame:
                    skipped_due_to_quality += 1
                    frame_count += 1
                    continue

                # Save frame temporarily
                temp_path = output_path / f"temp_frame_{saved_count:04d}.jpg"
                success = cv2.imwrite(str(temp_path), enhanced_frame, [cv2.IMWRITE_JPEG_QUALITY, quality])
                
                if not success or not temp_path.exists():
                    logger.error(f"Failed to save frame {saved_count}")
                    frame_count += 1
                    continue
                
                # Add EXIF metadata
                output_file = output_path / f"IMG_{saved_count:04d}.jpg"
                self._add_exif_metadata(
                    str(temp_path), 
                    str(output_file),
                    width, 
                    height,
                    frame_number=saved_count,
                    total_frames=effective_target_frames
                )
                
                # Remove temp file if it still exists
                if temp_path.exists():
                    temp_path.unlink()
                
                extracted_frames.append({
                    'filename': output_file.name,
                    'path': str(output_file),
                    'frame_number': frame_count,
                    'timestamp': frame_count / fps if fps > 0 else 0,
                    'quality_score': round(score, 3)
                })
                metrics_history.append(metrics)
                quality_scores.append(score)
                
                saved_count += 1
                
                if saved_count % 10 == 0:
                    logger.info(f"  Extracted {saved_count}/{num_frames} frames...")
                
                if saved_count >= effective_target_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        
        logger.info(f"✅ Extracted {saved_count} frames with EXIF metadata")
        if skipped_due_to_quality:
            logger.info(f"ℹ️  Skipped {skipped_due_to_quality} frames that failed quality gate")
        
        # Save extraction report
        quality_report = self._summarize_quality(metrics_history, quality_scores)

        report = {
            'success': True,
            'video_path': video_path,
            'video_stats': {
                'total_frames': total_frames,
                'fps': fps,
                'duration': duration,
                'resolution': f"{width}x{height}"
            },
            'extraction': {
                'frames_extracted': saved_count,
                'target_frames': effective_target_frames,
                'frame_interval': frame_interval,
                'skipped_due_to_quality': skipped_due_to_quality
            },
            'output_folder': str(output_path),
            'frames': extracted_frames,
            'camera_model': self.camera_model,
            'quality': quality_report
        }
        
        report_path = output_path / 'extraction_report.json'
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        return report
    
    def _add_exif_metadata(self, 
                          input_path: str, 
                          output_path: str,
                          width: int,
                          height: int,
                          frame_number: int,
                          total_frames: int):
        """Add comprehensive camera EXIF metadata using exiftool or piexif fallback"""
        
        if self.use_exiftool:
            # Use exiftool for complete Apple metadata
            success = self._inject_with_exiftool(
                input_path, output_path, width, height, 
                frame_number, total_frames
            )
            if success:
                return
            logger.warning("⚠️ exiftool injection failed, trying piexif fallback")
        
        # Fallback to piexif (less complete but still useful)
        self._inject_with_piexif(input_path, output_path, width, height)
    
    def _inject_with_exiftool(self, 
                              input_path: str,
                              output_path: str,
                              width: int,
                              height: int,
                              frame_number: int,
                              total_frames: int) -> bool:
        """Inject complete Apple metadata using exiftool"""
        
        # Calculate simulated GPS position (circular path around object)
        angle = (frame_number / total_frames) * 2 * math.pi
        lat_base = 37.7749  # San Francisco coordinates (example)
        lon_base = -122.4194
        radius = 0.0001  # ~10 meters radius
        
        lat = lat_base + (radius * math.cos(angle))
        lon = lon_base + (radius * math.sin(angle))
        
        # Sequential timestamp
        timestamp_sec = frame_number
        
        # Build exiftool command with complete iPhone metadata
        cmd = [
            'exiftool',
            '-overwrite_original',
            '-q',  # Quiet mode
            
            # Basic camera info
            '-Make=Apple',
            f'-Model={self.camera_model}',
            f'-LensModel={self.camera_specs["lens_model"]}',
            '-Software=iOS 17.0',
            
            # Critical sensor data
            f'-FocalLength={self.camera_specs["focal_length"]}',
            f'-FocalLengthIn35mmFormat={self.camera_specs["focal_length_35mm"]}',
            f'-FNumber={self.camera_specs["f_number"]}',
            
            # Image dimensions (use original for best quality)
            f'-ImageWidth={width}',
            f'-ImageHeight={height}',
            f'-ExifImageWidth={width}',
            f'-ExifImageHeight={height}',
            
            # Exposure data
            '-ISO=400',
            '-ExposureTime=1/60',
            '-ExposureMode=Auto',
            '-WhiteBalance=Auto',
            '-ExposureProgram=Program AE',
            
            # GPS data (simulated circular camera path)
            f'-GPSLatitude={abs(lat)}',
            f'-GPSLongitude={abs(lon)}',
            f'-GPSLatitudeRef={"N" if lat >= 0 else "S"}',
            f'-GPSLongitudeRef={"W" if lon < 0 else "E"}',
            '-GPSAltitude=10',
            '-GPSAltitudeRef=Above Sea Level',
            
            # Sequential timestamps
            f'-CreateDate=2024:10:14 12:00:{timestamp_sec:02d}',
            f'-DateTimeOriginal=2024:10:14 12:00:{timestamp_sec:02d}',
            f'-ModifyDate=2024:10:14 12:00:{timestamp_sec:02d}',
            
            # Apple-specific fields
            f'-ImageUniqueID=APPLE{frame_number:08d}',
            '-ColorSpace=sRGB',
            '-Orientation=Horizontal (normal)',
            
            # Resolution
            '-XResolution=72',
            '-YResolution=72',
            '-ResolutionUnit=inches',
            
            input_path
        ]
        
        try:
            # First copy temp file to output path
            import shutil
            shutil.copy2(input_path, output_path)
            
            # Then run exiftool on the output file
            cmd[-1] = output_path  # Replace input_path with output_path in command
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            
            return True
            
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            logger.error(f"exiftool failed: {e.stderr if hasattr(e, 'stderr') else e}")
            return False
        except Exception as e:
            logger.error(f"File operation failed: {e}")
            return False
    
    def _inject_with_piexif(self, 
                           input_path: str,
                           output_path: str,
                           width: int,
                           height: int):
        """Fallback: Basic EXIF injection with piexif"""
        try:
            if piexif is None:
                raise ImportError("piexif not installed")
            
            img = Image.open(input_path)
            
            # Minimal EXIF data
            exif_dict = {
                "0th": {
                    piexif.ImageIFD.Make: b"Apple",
                    piexif.ImageIFD.Model: self.camera_model.encode('utf-8'),
                },
                "Exif": {
                    piexif.ExifIFD.FocalLength: (int(float(self.camera_specs["focal_length"]) * 100), 100),
                    piexif.ExifIFD.FocalLengthIn35mmFilm: int(self.camera_specs["focal_length_35mm"]),
                }
            }
            
            exif_bytes = piexif.dump(exif_dict)
            img.save(output_path, "jpeg", exif=exif_bytes, quality=95)
            logger.info("  Used piexif fallback (basic EXIF only)")
            
        except Exception as e:
            logger.warning(f"⚠️ piexif unavailable ({e}), saving without EXIF")
            img = Image.open(input_path)
            img.save(output_path, "jpeg", quality=95)

    def _determine_target_frame_count(self, duration: float, fps: float, requested_target: int) -> int:
        """Boost target frames for longer videos (2+ minutes) to preserve detail."""
        if duration <= 0:
            return requested_target
        if duration >= 90:  # 1.5 minutes or longer
            boosted = int(min(280, max(requested_target, duration * 1.5)))
            if boosted != requested_target:
                logger.info(f"⚙️  Boosting target frames from {requested_target} to {boosted} for long video ({duration:.1f}s)")
            return boosted
        return requested_target

    def _enhance_frame_colors(self, frame: np.ndarray) -> np.ndarray:
        """Apply white balance and local contrast enhancement for consistent colors."""
        balanced = self._apply_gray_world_balance(frame)
        lab = cv2.cvtColor(balanced, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        if not hasattr(self, '_clahe'):
            self._clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = self._clahe.apply(l)
        lab = cv2.merge((l, a, b))
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return enhanced

    @staticmethod
    def _apply_gray_world_balance(frame: np.ndarray) -> np.ndarray:
        """Gray-world white balance to neutralize color casts."""
        frame_float = frame.astype(np.float32)
        avg_bgr = frame_float.mean(axis=(0, 1))
        gray_value = np.mean(avg_bgr)
        scale = gray_value / (avg_bgr + 1e-6)
        balanced = frame_float * scale
        return np.clip(balanced, 0, 255).astype(np.uint8)

    @staticmethod
    def _compute_quality_metrics(frame: np.ndarray) -> Dict[str, float]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        lap_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        brightness = float(np.mean(hsv[:, :, 2]))
        saturation = float(np.mean(hsv[:, :, 1]))
        contrast = float(frame.std())
        return {
            'sharpness': float(lap_var),
            'brightness': brightness,
            'saturation': saturation,
            'contrast': contrast
        }

    def _frame_quality_score(self, metrics: Dict[str, float]) -> float:
        sharp_norm = min(metrics['sharpness'] / (self.quality_thresholds['sharpness'] * 1.6), 1.5)
        brightness_low, brightness_high = self.quality_thresholds['brightness']
        brightness_mid = (brightness_low + brightness_high) / 2
        brightness_norm = 1 - abs(metrics['brightness'] - brightness_mid) / (brightness_high - brightness_low + 1e-6)
        brightness_norm = max(0.0, min(brightness_norm * 1.5, 1.2))
        saturation_norm = min(metrics['saturation'] / (self.quality_thresholds['saturation'] * 1.3), 1.2)
        contrast_norm = min(metrics['contrast'] / (self.quality_thresholds['contrast'] * 1.3), 1.2)
        score = (sharp_norm * 0.45) + (brightness_norm * 0.2) + (saturation_norm * 0.2) + (contrast_norm * 0.15)
        return float(max(0.0, min(score, 1.5)))

    def _frame_meets_quality_requirements(
        self,
        metrics: Dict[str, float],
        score: float,
        saved_count: int,
        target_frames: int,
        total_frames: int,
        current_frame_index: int
    ) -> bool:
        """Dynamically gate frames while guaranteeing enough samples."""
        frames_remaining = max(0, total_frames - current_frame_index)
        frames_needed = max(0, target_frames - saved_count)
        if frames_remaining <= frames_needed:
            return True
        if metrics['sharpness'] < self.quality_thresholds['sharpness'] * 0.6:
            return False
        brightness_low, brightness_high = self.quality_thresholds['brightness']
        if metrics['brightness'] < brightness_low * 0.8 or metrics['brightness'] > brightness_high * 1.1:
            return score >= 0.85
        if metrics['saturation'] < self.quality_thresholds['saturation'] * 0.6:
            return score >= 0.9
        return score >= 0.55

    @staticmethod
    def _summarize_quality(metrics_history: List[Dict[str, float]], quality_scores: List[float]) -> Dict[str, float]:
        if not metrics_history:
            return {}
        avg_metrics = {
            key: float(np.mean([m[key] for m in metrics_history]))
            for key in metrics_history[0].keys()
        }
        return {
            'average_quality_score': float(np.mean(quality_scores)),
            'quality_score_range': [float(np.min(quality_scores)), float(np.max(quality_scores))],
            'average_metrics': avg_metrics,
            'samples': len(metrics_history)
        }
    
    @staticmethod
    def get_video_metadata(video_path: str) -> Dict:
        """Extract metadata from video using ffprobe"""
        try:
            result = subprocess.run([
                'ffprobe', '-v', 'quiet', 
                '-print_format', 'json', 
                '-show_streams', 
                video_path
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                return json.loads(result.stdout)
        except Exception as e:
            logger.warning(f"Could not extract video metadata: {e}")
        
        return {}


def process_video_for_photogrammetry(video_path: str, 
                                     output_folder: str,
                                     target_frames: int = 150,
                                     camera_model: str = "iPhone 14 Pro") -> Dict:
    """
    Main function to convert video to photogrammetry-ready images - HIGH QUALITY MODE
    
    Args:
        video_path: Path to video file (.mov, .mp4, etc.)
        output_folder: Where to save extracted frames
        target_frames: Number of frames to extract (default 150 - UPGRADED)
        camera_model: iPhone model for EXIF data
        
    Returns:
        Report dictionary with extraction results
    """
    extractor = VideoFrameExtractor(camera_model=camera_model)
    return extractor.extract_frames(video_path, output_folder, target_frames)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python video_to_images.py <video_path> <output_folder> [num_frames]")
        print("\nExample:")
        print("  python video_to_images.py myvideo.mov ./frames 150")
        print("\nHIGH QUALITY MODE: Extracts 150 frames at 98% JPEG quality by default")
        sys.exit(1)
    
    video_path = sys.argv[1]
    output_folder = sys.argv[2]
    num_frames = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    
    result = process_video_for_photogrammetry(video_path, output_folder, num_frames)
    
    if result['success']:
        print(f"\n✅ Success! Extracted {result['extraction']['frames_extracted']} frames")
        print(f"📁 Output: {result['output_folder']}")
    else:
        print("\n❌ Failed to process video")
        sys.exit(1)
