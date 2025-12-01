"""Model invoker for Amazon Bedrock interactions."""

import json
import time
import logging
from typing import Dict, Any, Optional
import boto3
from botocore.exceptions import ClientError

from .config import Config

logger = logging.getLogger(__name__)


class ModelInvoker:
    """Handles invocation of Amazon Bedrock models."""
    
    def __init__(self, region: str = None):
        """
        Initialize the model invoker.
        
        Args:
            region: AWS region for Bedrock service
        """
        self.region = region or Config.AWS_REGION
        self.bedrock_runtime = boto3.client(
            'bedrock-runtime',
            region_name=self.region
        )
    
    def invoke(
        self,
        prompt: str,
        model_id: str = None,
        temperature: float = 0.0,
        max_tokens: int = 2000,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Invoke a Bedrock model with the given prompt.
        
        Args:
            prompt: The input prompt
            model_id: Model identifier (defaults to config)
            temperature: Sampling temperature (0.0-1.0)
            max_tokens: Maximum tokens to generate
            **kwargs: Additional model-specific parameters
            
        Returns:
            Dictionary containing the response and metadata
        """
        model_id = model_id or Config.BEDROCK_MODEL_ID
        
        try:
            start_time = time.time()
            
            # Prepare request body based on model family
            if 'anthropic.claude' in model_id:
                body = self._prepare_claude_request(
                    prompt, temperature, max_tokens, **kwargs
                )
            else:
                raise ValueError(f"Unsupported model: {model_id}")
            
            # Invoke model
            response = self.bedrock_runtime.invoke_model(
                modelId=model_id,
                body=json.dumps(body)
            )
            
            elapsed_time = time.time() - start_time
            
            # Parse response
            response_body = json.loads(response['body'].read())
            output_text = self._extract_output(response_body, model_id)
            
            return {
                'success': True,
                'output': output_text,
                'model_id': model_id,
                'elapsed_time': elapsed_time,
                'metadata': {
                    'temperature': temperature,
                    'max_tokens': max_tokens,
                    'response_body': response_body
                }
            }
            
        except ClientError as e:
            logger.error(f"AWS ClientError invoking model: {e}")
            return {
                'success': False,
                'error': str(e),
                'model_id': model_id
            }
        except Exception as e:
            logger.error(f"Error invoking model: {e}")
            return {
                'success': False,
                'error': str(e),
                'model_id': model_id
            }
    
    def _prepare_claude_request(
        self,
        prompt: str,
        temperature: float,
        max_tokens: int,
        **kwargs
    ) -> Dict[str, Any]:
        """Prepare request body for Claude models."""
        # Claude 3 format
        if 'claude-3' in kwargs.get('model_id', ''):
            return {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
        # Claude 2 format
        else:
            return {
                "prompt": f"\n\nHuman: {prompt}\n\nAssistant:",
                "temperature": temperature,
                "max_tokens_to_sample": max_tokens,
                "top_p": kwargs.get('top_p', 0.9),
                "stop_sequences": kwargs.get('stop_sequences', ["\n\nHuman:"])
            }
    
    def _extract_output(self, response_body: Dict, model_id: str) -> str:
        """Extract output text from model response."""
        if 'claude-3' in model_id:
            # Claude 3 format
            return response_body.get('content', [{}])[0].get('text', '')
        else:
            # Claude 2 format
            return response_body.get('completion', '')
    
    def compare_models(
        self,
        prompt: str,
        models: list = None,
        **kwargs
    ) -> Dict[str, Dict[str, Any]]:
        """
        Compare multiple models on the same prompt.
        
        Args:
            prompt: The input prompt
            models: List of model IDs to compare
            **kwargs: Additional parameters for invocation
            
        Returns:
            Dictionary with results for each model
        """
        models = models or Config.AVAILABLE_MODELS
        results = {}
        
        for model_id in models:
            logger.info(f"Testing model: {model_id}")
            result = self.invoke(prompt, model_id=model_id, **kwargs)
            
            if result['success']:
                results[model_id] = {
                    'elapsed_time': result['elapsed_time'],
                    'output_length': len(result['output']),
                    'output_sample': result['output'][:200] + "..." if len(result['output']) > 200 else result['output'],
                    'full_output': result['output']
                }
            else:
                results[model_id] = {
                    'error': result['error']
                }
        
        return results
