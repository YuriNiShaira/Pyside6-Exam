# image_processor.py
import io
from PIL import Image

class ImageColorAnalyzer:
    """Handles image loading and color analysis logic independently of the GUI."""
    
    @staticmethod
    def find_dominant_hex(image_bytes: bytes) -> str:
        """Analyzes image bytes and returns the dominant color as a Hex string."""
        if not image_bytes:
            return "#FFFFFF"
            
        # Load and normalize image
        pil_img = Image.open(io.BytesIO(image_bytes))
        pil_img = pil_img.convert('RGB')
        
        # Downsample aggressively to boost performance
        pil_img.thumbnail((100, 100))
        
        # Extract pixel color frequencies
        colors = pil_img.getcolors(10000)
        if not colors:
            return "#FFFFFF"
            
        # Sort by pixel count to extract the most dominant RGB tuple
        dominant_rgb = max(colors, key=lambda item: item[0])[1]
        
        # Format to standard hex string
        return '#{:02x}{:02x}{:02x}'.format(*dominant_rgb)