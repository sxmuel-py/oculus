import cv2
import numpy as np
from rich.console import Console
from config import CONFIDENCE_THRESHOLD

console = Console()

# We use OpenCV's built-in Haar Cascades to detect faces mathematically.
# This requires ZERO external downloads as it's packaged with python-opencv.
FACE_CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def analyze_image(file_path: str) -> dict:
    """
    Passes an image through a mathematical heuristic engine.
    It calculates the ratio of exposed human skin to face area.
    If the image has a massive amount of skin but no/very small face, it is mathematically flagged as NSFW.
    Works for both single images and intercepted video frames.
    """
    try:
        # Load the image
        img = cv2.imread(file_path)
        if img is None:
            return {"is_nsfw": False, "confidence": 0.0, "error": "Could not read image"}

        # Resize for faster processing
        height, width = img.shape[:2]
        max_dim = 600
        if max(height, width) > max_dim:
            scale = max_dim / max(height, width)
            img = cv2.resize(img, (int(width * scale), int(height * scale)))

        total_pixels = img.shape[0] * img.shape[1]

        # 1. Detect Skin (Using YCrCb color space which is highly robust to different lighting/races)
        # Convert BGR to YCrCb
        YCrCb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        
        # Define the mathematical bounds for human skin in YCrCb space
        min_YCrCb = np.array([0, 133, 77], np.uint8)
        max_YCrCb = np.array([235, 173, 127], np.uint8)
        
        # Create a binary mask where skin pixels are white(255) and everything else is black(0)
        skin_mask = cv2.inRange(YCrCb, min_YCrCb, max_YCrCb)
        
        # Calculate total skin area
        skin_pixels = cv2.countNonZero(skin_mask)
        skin_ratio = skin_pixels / total_pixels

        # 2. Detect Faces (To establish safe context)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = FACE_CASCADE.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        face_pixels = 0
        for (x, y, w, h) in faces:
            face_pixels += w * h
            
        face_ratio = face_pixels / total_pixels

        # 3. The Heuristic Math
        # If there is very little skin, it's definitely safe
        if skin_ratio < 0.10:
            return {"is_nsfw": False, "confidence": skin_ratio, "error": None}

        # The core NSFW logic: High skin, but very little face to justify it = Explicit
        # Meaning: A close-up face selfie has high skin, but high face ratio (Safe). 
        # A full body nude has high skin, but tiny/zero face ratio (NSFW).
        is_nsfw = False
        
        if face_ratio > 0.0:
            # Ratio of skin to face. If there's 5x more skin than face, that's highly suggestive.
            skin_to_face_ratio = skin_ratio / face_ratio
            if skin_to_face_ratio > 5.0 and skin_ratio > CONFIDENCE_THRESHOLD:
                is_nsfw = True
        else:
            # No face detected at all, but lots of skin detected.
            if skin_ratio > CONFIDENCE_THRESHOLD:
                is_nsfw = True

        # Artificial "confidence" score scaled from 0.0 to 1.0 based on how much skin breached the threshold
        confidence = min(skin_ratio * 1.5, 0.99) if is_nsfw else skin_ratio

        return {
            "is_nsfw": is_nsfw,
            "confidence": confidence,
            "error": None
        }

    except Exception as e:
        return {
            "is_nsfw": False,
            "confidence": 0.0,
            "error": str(e)
        }
