"""
LLM client for Ollama integration
Handles communication with local Ollama instance
"""

import logging
import requests
from typing import Optional, Dict, Any

import config

logger = logging.getLogger(__name__)


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(
        self,
        base_url: str = config.OLLAMA_BASE_URL,
        model: str = config.OLLAMA_MODEL,
        timeout: int = config.LLM_TIMEOUT
    ):
        """
        Initialize Ollama client
        
        Args:
            base_url: Ollama API base URL
            model: Model name to use
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.api_endpoint = f"{self.base_url}/api/generate"
        
    def check_connection(self) -> bool:
        """
        Check if Ollama is running and accessible
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            response.raise_for_status()
            logger.info("Ollama connection successful")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama connection failed: {e}")
            return False
    
    def list_models(self) -> list:
        """
        List available models
        
        Returns:
            List of model names
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            models = [model['name'] for model in data.get('models', [])]
            return models
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return []
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        stream: bool = False
    ) -> Optional[str]:
        """
        Generate response from LLM
        
        Args:
            prompt: User prompt/context
            system_prompt: System prompt for model behavior
            stream: Whether to stream the response
            
        Returns:
            Generated text or None on error
        """
        if system_prompt is None:
            system_prompt = config.SYSTEM_PROMPT
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "system": system_prompt,
            "stream": stream,
            "options": {
                "temperature": 0.7,
                "num_predict": 150  # Limit response length for verbal output
            }
        }
        
        try:
            logger.info(f"Sending request to Ollama ({self.model})")
            logger.debug(f"Prompt length: {len(prompt)} chars")
            
            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                # Handle streaming response
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        data = line.decode('utf-8')
                        import json
                        chunk = json.loads(data)
                        if 'response' in chunk:
                            full_response += chunk['response']
                        if chunk.get('done', False):
                            break
                return full_response.strip()
            else:
                # Handle non-streaming response
                data = response.json()
                result = data.get('response', '').strip()
                logger.info(f"Received response ({len(result)} chars)")
                logger.debug(f"Response: {result[:100]}...")
                return result
                
        except requests.exceptions.Timeout:
            logger.error("Ollama request timed out")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error in LLM generation: {e}")
            return None
    
    def generate_from_context(self, context: str) -> Optional[str]:
        """
        Generate response based on transcription context
        
        Args:
            context: Transcribed conversation text
            
        Returns:
            Generated response or None
        """
        if not context or not context.strip():
            logger.warning("Empty context provided to LLM")
            return None
        
        prompt = f"Conversation transcript:\n\n{context}\n\nPlease provide your response:"
        
        return self.generate(prompt)
