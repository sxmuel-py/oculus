import os
from PIL import Image
from transformers import pipeline
from rich.console import Console
from config import CONFIDENCE_THRESHOLD

console = Console()

# We use a highly accurate, lightweight Vision Transformer fine-tuned for NSFW detection.
# Local caching ensures we only download it once.
MODEL_NAME = "Falconsai/nsfw_image_detection"

# Singleton pattern so we don't reload the 350MB model into RAM for every single image
_classifier = None

def get_classifier():
    global _classifier
    if _classifier is None:
        console.print(f"[dim]Loading AI Model ({MODEL_NAME}) into memory...[/dim]")
        # Suppress symlink warnings
        os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
        _classifier = pipeline("image-classification", model=MODEL_NAME)
    return _classifier

def analyze_image(file_path: str) -> dict:
    """
    Passes an image through the local neural network.
    Returns a dict with 'is_nsfw' boolean and 'confidence' float.
    """
    try:
        classifier = get_classifier()
        # Open image locally
        image = Image.open(file_path)
        
        # Ensure it's in RGB mode (required by the ViT model)
        if image.mode != "RGB":
            image = image.convert("RGB")
            
        results = classifier(image)
        
        # The model returns a list of dicts like:
        # [{'label': 'normal', 'score': 0.99}, {'label': 'nsfw', 'score': 0.01}]
        is_nsfw = False
        nsfw_score = 0.0
        
        for res in results:
            if res['label'] == 'nsfw':
                nsfw_score = res['score']
                if nsfw_score >= CONFIDENCE_THRESHOLD:
                    is_nsfw = True
                break
                
        return {
            "is_nsfw": is_nsfw,
            "confidence": nsfw_score,
            "error": None
        }
        
    except Exception as e:
        return {
            "is_nsfw": False,
            "confidence": 0.0,
            "error": str(e)
        }
