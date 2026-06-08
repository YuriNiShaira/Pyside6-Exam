# api_client.py
import requests

class ApiNinjasClient:
    """Handles all communication with the API Ninjas service."""
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.api-ninjas.com/v1/randomimage"

    def fetch_random_image(self) -> bytes:
        """Fetches raw image bytes from the API."""
        headers = {
            'X-Api-Key': self.api_key, 
            'Accept': 'image/jpg'
        }
        response = requests.get(self.base_url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            raise RuntimeError(f"API Error: Status code {response.status_code}")
            
        return response.content