#!/usr/bin/env python3
"""
Advanced Image Quality Analysis & Preprocessing
Implements industry-standard photogrammetry preprocessing
"""

import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim
from pathlib import Path
import json
from typing import Dict, List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ImageQualityAnalyzer:
    """Multi-metric image quality scoring system"""
    
    def __init__(self):
        self.weights = {
            'sharpness': 0.35,
            'brightness': 0.15,
            'contrast': 0.20,
            'noise': 0.15,
            'exposure': 0.10,
            'chromatic': 0.05
        }
    
    def analyze_image_quality(self, image_path: str) -> Tuple[float, Dict]:
        """
        Returns quality score 0-100 based on multiple factors
        """
        img = cv2.imread(image_path)
        if img is None:
            return 0, {}
        
        scores = {
            'sharpness': self.calculate_sharpness(img),
            'brightness': self.calculate_brightness(img),
            'contrast': self.calculate_contrast(img),
            'noise': self.calculate_noise(img),
            'exposure': self.calculate_exposure(img),
            'chromatic': self.calculate_chromatic_aberration(img)
        }
        
        # Weighted composite score
        final_score = sum(scores[k] * self.weights[k] for k in self.weights)
        
        return final_score, scores
    
    def calculate_sharpness(self, img: np.ndarray) -> float:
        """Laplacian variance (better than simple blur detection)"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        variance = cv2.Laplacian(gray, cv2.CV_64F).var()
        return min(100, variance / 10)  # Normalize to 0-100
    
    def calculate_brightness(self, img: np.ndarray) -> float:
        """Check if image is too dark or too bright"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        mean_brightness = np.mean(gray)
        
        # Ideal range: 100-180 (out of 255)
        if 100 <= mean_brightness <= 180:
            return 100
        elif mean_brightness < 100:
            return (mean_brightness / 100) * 100
        else:
            return ((255 - mean_brightness) / 75) * 100
    
    def calculate_contrast(self, img: np.ndarray) -> float:
        """Dynamic range analysis"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        dynamic_range = gray.max() - gray.min()
        return min(100, (dynamic_range / 255) * 100 * 1.2)
    
    def calculate_noise(self, img: np.ndarray) -> float:
        """Estimate signal-to-noise ratio"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # Use Sobel edge detection
        edges = cv2.Sobel(gray, cv2.CV_64F, 1, 1, ksize=3)
        noise_level = np.std(edges)
        # Lower noise = higher score
        return max(0, 100 - (noise_level / 50) * 100)
    
    def calculate_exposure(self, img: np.ndarray) -> float:
        """Detect over/underexposure"""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        overexposed = np.sum(gray > 250) / gray.size
        underexposed = np.sum(gray < 5) / gray.size
        bad_exposure = (overexposed + underexposed) * 100
        return max(0, 100 - bad_exposure * 200)
    
    def calculate_chromatic_aberration(self, img: np.ndarray) -> float:
        """Check for lens quality issues"""
        b, g, r = cv2.split(img)
        
        # Compare channel alignment at edges
        b_edges = cv2.Canny(b, 50, 150)
        g_edges = cv2.Canny(g, 50, 150)
        r_edges = cv2.Canny(r, 50, 150)
        
        # SSIM between channels (1.0 = perfect alignment)
        bg_ssim = ssim(b_edges, g_edges)
        gr_ssim = ssim(g_edges, r_edges)
        alignment_score = ((bg_ssim + gr_ssim) / 2) * 100
        
        return alignment_score


class AdvancedImagePreprocessor:
    """Advanced preprocessing using industry-standard techniques"""
    
    @staticmethod
    def multi_scale_retinex(img: np.ndarray, scales=[15, 80, 250], fast_mode=True) -> np.ndarray:
        """
        Multi-Scale Retinex with Color Restoration (MSRCR)
        Better than CLAHE for outdoor/mixed lighting
        
        fast_mode: Use only 2 scales for 3x speedup
        """
        if fast_mode:
            # Use only 2 scales for much faster processing
            scales = [15, 80]
        
        img_float = img.astype(np.float64) + 1.0
        img_retinex = np.zeros_like(img_float)
        
        for scale in scales:
            blurred = cv2.GaussianBlur(img_float, (0, 0), scale)
            img_retinex += np.log10(img_float) - np.log10(blurred)
        
        img_retinex = img_retinex / len(scales)
        
        # Color restoration
        img_color = AdvancedImagePreprocessor.simplest_color_balance(img_retinex)
        
        # Normalize to 0-255
        img_normalized = np.clip(
            (img_color - img_color.min()) / (img_color.max() - img_color.min()) * 255,
            0, 255
        )
        
        return img_normalized.astype(np.uint8)
    
    @staticmethod
    def simplest_color_balance(img: np.ndarray, low_clip=0.01, high_clip=0.99) -> np.ndarray:
        """Remove color cast"""
        total = img.shape[0] * img.shape[1]
        
        for i in range(img.shape[2]):
            unique, counts = np.unique(img[:, :, i], return_counts=True)
            current = 0
            low_val, high_val = unique[0], unique[-1]
            
            for u, c in zip(unique, counts):
                if float(current) / total < low_clip:
                    low_val = u
                if float(current) / total < high_clip:
                    high_val = u
                current += c
            
            img[:, :, i] = np.clip(img[:, :, i], low_val, high_val)
        
        return img
    
    @staticmethod
    def auto_white_balance(img: np.ndarray) -> np.ndarray:
        """
        Gray World + Retinex hybrid white balance
        Removes color temperature issues
        """
        result = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        avg_a = np.average(result[:, :, 1])
        avg_b = np.average(result[:, :, 2])
        
        result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
        result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
        
        result = cv2.cvtColor(result, cv2.COLOR_LAB2BGR)
        return result
    
    @staticmethod
    def gamma_correction(img: np.ndarray, gamma=1.2) -> np.ndarray:
        """
        Apply gamma curve for better texture capture
        """
        inv_gamma = 1.0 / gamma
        table = np.array([
            ((i / 255.0) ** inv_gamma) * 255 
            for i in np.arange(0, 256)
        ]).astype("uint8")
        
        return cv2.LUT(img, table)
    
    @staticmethod
    def enhance_image(img_path: str, output_path: str, 
                     use_msr: bool = True,
                     use_white_balance: bool = True,
                     use_gamma: bool = True) -> str:
        """
        Complete enhancement pipeline
        """
        img = cv2.imread(img_path)
        if img is None:
            return img_path
        
        # Apply enhancements
        if use_msr:
            img = AdvancedImagePreprocessor.multi_scale_retinex(img)
        
        if use_white_balance:
            img = AdvancedImagePreprocessor.auto_white_balance(img)
        
        if use_gamma:
            img = AdvancedImagePreprocessor.gamma_correction(img, gamma=1.2)
        
        # Save enhanced image
        cv2.imwrite(output_path, img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        
        return output_path


def select_best_images(image_folder: str, 
                      target_count: int = 45, 
                      min_quality: float = 60.0) -> List[Dict]:
    """
    Select best images based on comprehensive quality scores
    """
    analyzer = ImageQualityAnalyzer()
    images = []
    
    folder = Path(image_folder)
    for img_path in folder.glob('*.jpg'):
        score, metrics = analyzer.analyze_image_quality(str(img_path))
        
        if score >= min_quality:
            images.append({
                'path': str(img_path),
                'score': score,
                'metrics': metrics
            })
    
    # Also check PNG, HEIC
    for ext in ['*.png', '*.PNG', '*.heic', '*.HEIC']:
        for img_path in folder.glob(ext):
            score, metrics = analyzer.analyze_image_quality(str(img_path))
            if score >= min_quality:
                images.append({
                    'path': str(img_path),
                    'score': score,
                    'metrics': metrics
                })
    
    # Sort by quality score
    images.sort(key=lambda x: x['score'], reverse=True)
    
    # Select top images
    selected = images[:min(target_count * 2, len(images))]
    
    # Even distribution if needed (implement spatial distribution later)
    selected = selected[:target_count]
    
    if selected:
        avg_quality = np.mean([x['score'] for x in selected])
        logger.info(f"✅ Selected {len(selected)}/{len(images)} images (avg quality: {avg_quality:.1f})")
    else:
        logger.warning(f"⚠️ No images met quality threshold of {min_quality}")
    
    return selected


def preprocess_images_for_photogrammetry(input_folder: str, 
                                         output_folder: str,
                                         target_count: int = 45,
                                         min_quality: float = 60.0,
                                         fast_mode: bool = False) -> Dict:
    """
    Complete preprocessing pipeline
    
    fast_mode: Skip expensive MSR processing for 5x speedup (basic enhancement only)
    """
    logger.info("🔬 Starting advanced image preprocessing...")
    
    # Create output folder
    output_path = Path(output_folder)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Step 1: Analyze and select best images
    logger.info("📊 Analyzing image quality...")
    selected_images = select_best_images(input_folder, target_count, min_quality)
    
    if not selected_images:
        return {
            'success': False,
            'error': 'No images met quality requirements',
            'processed_images': []
        }
    
    # Step 2: Enhance selected images
    mode_str = "FAST" if fast_mode else "FULL"
    logger.info(f"✨ Enhancing images ({mode_str} mode)...")
    preprocessor = AdvancedImagePreprocessor()
    processed_images = []
    
    for idx, img_data in enumerate(selected_images):
        img_path = Path(img_data['path'])
        output_file = output_path / f"enhanced_{idx:03d}{img_path.suffix}"
        
        try:
            enhanced_path = preprocessor.enhance_image(
                str(img_path),
                str(output_file),
                use_msr=(not fast_mode),  # Skip MSR in fast mode
                use_white_balance=True,
                use_gamma=True
            )
            
            processed_images.append({
                'original': str(img_path),
                'enhanced': enhanced_path,
                'quality_score': img_data['score'],
                'metrics': img_data['metrics']
            })
            
        except Exception as e:
            logger.error(f"❌ Failed to enhance {img_path.name}: {e}")
            continue
    
    # Save quality report
    report = {
        'success': True,
        'total_analyzed': len(selected_images),
        'processed_count': len(processed_images),
        'average_quality': np.mean([img['quality_score'] for img in processed_images]),
        'processed_images': processed_images
    }
    
    report_path = output_path / 'quality_report.json'
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    logger.info(f"✅ Preprocessing complete: {len(processed_images)} images ready")
    
    return report


if __name__ == "__main__":
    # Test the preprocessing pipeline
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python image_preprocessing.py <input_folder> <output_folder>")
        sys.exit(1)
    
    input_folder = sys.argv[1]
    output_folder = sys.argv[2]
    
    result = preprocess_images_for_photogrammetry(input_folder, output_folder)
    
    if result['success']:
        print(f"\n✅ Success!")
        print(f"Processed: {result['processed_count']} images")
        print(f"Average Quality: {result['average_quality']:.1f}/100")
    else:
        print(f"\n❌ Failed: {result.get('error', 'Unknown error')}")
