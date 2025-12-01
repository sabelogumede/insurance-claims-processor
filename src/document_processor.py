"""Main document processor for insurance claims."""

import json
import logging
from typing import Dict, Any, Optional
import boto3
from botocore.exceptions import ClientError

from .config import Config
from .prompt_templates import PromptTemplateManager
from .model_invoker import ModelInvoker
from .content_validator import ContentValidator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Processes insurance claim documents using Amazon Bedrock."""
    
    def __init__(self, bucket_name: str = None):
        """
        Initialize the document processor.
        
        Args:
            bucket_name: S3 bucket name for document storage
        """
        self.bucket_name = bucket_name or Config.S3_BUCKET_NAME
        self.s3_client = boto3.client('s3', region_name=Config.AWS_REGION)
        self.prompt_manager = PromptTemplateManager()
        self.model_invoker = ModelInvoker()
        self.validator = ContentValidator()
    
    def upload_document(
        self,
        file_path: str,
        s3_key: str = None
    ) -> Dict[str, Any]:
        """
        Upload a document to S3.
        
        Args:
            file_path: Local path to the document
            s3_key: S3 key (optional, will use filename if not provided)
            
        Returns:
            Dictionary with upload results
        """
        try:
            if not s3_key:
                import os
                s3_key = f"{Config.S3_CLAIMS_PREFIX}{os.path.basename(file_path)}"
            
            self.s3_client.upload_file(file_path, self.bucket_name, s3_key)
            
            logger.info(f"Uploaded {file_path} to s3://{self.bucket_name}/{s3_key}")
            
            return {
                'success': True,
                'bucket': self.bucket_name,
                'key': s3_key,
                's3_uri': f"s3://{self.bucket_name}/{s3_key}"
            }
            
        except ClientError as e:
            logger.error(f"Error uploading document: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_document_from_s3(self, key: str) -> Optional[str]:
        """
        Retrieve document text from S3.
        
        Args:
            key: S3 object key
            
        Returns:
            Document text or None if error
        """
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=key
            )
            document_text = response['Body'].read().decode('utf-8')
            return document_text
            
        except ClientError as e:
            logger.error(f"Error retrieving document from S3: {e}")
            return None
    
    def extract_information(
        self,
        document_text: str,
        model_id: str = None
    ) -> Dict[str, Any]:
        """
        Extract structured information from claim document.
        
        Args:
            document_text: The document content
            model_id: Bedrock model to use (optional)
            
        Returns:
            Dictionary with extracted information
        """
        # Get extraction prompt
        prompt = self.prompt_manager.get_prompt(
            'extract_info',
            document_text=document_text
        )
        
        # Invoke model
        result = self.model_invoker.invoke(
            prompt=prompt,
            model_id=model_id,
            temperature=0.0,
            max_tokens=2000
        )
        
        if not result['success']:
            return {
                'success': False,
                'error': result.get('error', 'Unknown error')
            }
        
        # Validate and parse JSON output
        is_valid_json, parsed_data, issues = \
            self.validator.validate_json_output(result['output'])
        
        if not is_valid_json:
            return {
                'success': False,
                'error': 'Invalid JSON output',
                'issues': issues,
                'raw_output': result['output']
            }
        
        # Validate claim data
        is_valid_claim, claim_issues = self.validator.validate_claim(parsed_data)
        
        return {
            'success': True,
            'extracted_info': parsed_data,
            'validation': {
                'is_valid': is_valid_claim,
                'issues': claim_issues
            },
            'metadata': {
                'model_id': result['model_id'],
                'elapsed_time': result['elapsed_time']
            }
        }
    
    def generate_summary(
        self,
        extracted_info: Dict[str, Any],
        model_id: str = None,
        policy_context: str = None
    ) -> Dict[str, Any]:
        """
        Generate a summary of the claim.
        
        Args:
            extracted_info: Extracted claim information
            model_id: Bedrock model to use (optional)
            policy_context: Optional policy information for RAG
            
        Returns:
            Dictionary with summary
        """
        # Choose template based on whether we have policy context
        if policy_context:
            template_name = 'generate_summary_with_policy'
            prompt = self.prompt_manager.get_prompt(
                template_name,
                extracted_info=json.dumps(extracted_info, indent=2),
                policy_context=policy_context
            )
        else:
            template_name = 'generate_summary'
            prompt = self.prompt_manager.get_prompt(
                template_name,
                extracted_info=json.dumps(extracted_info, indent=2)
            )
        
        # Invoke model
        result = self.model_invoker.invoke(
            prompt=prompt,
            model_id=model_id,
            temperature=0.7,
            max_tokens=1000
        )
        
        if not result['success']:
            return {
                'success': False,
                'error': result.get('error', 'Unknown error')
            }
        
        return {
            'success': True,
            'summary': result['output'],
            'metadata': {
                'model_id': result['model_id'],
                'elapsed_time': result['elapsed_time'],
                'used_policy_context': policy_context is not None
            }
        }
    
    def process_document(
        self,
        bucket: str = None,
        key: str = None,
        document_text: str = None,
        model_id: str = None,
        policy_context: str = None
    ) -> Dict[str, Any]:
        """
        Complete processing pipeline for a claim document.
        
        Args:
            bucket: S3 bucket name (uses default if not provided)
            key: S3 object key
            document_text: Direct document text (if not using S3)
            model_id: Bedrock model to use
            policy_context: Optional policy information for RAG
            
        Returns:
            Dictionary with complete processing results
        """
        # Get document text
        if document_text is None:
            if key is None:
                return {
                    'success': False,
                    'error': 'Must provide either document_text or S3 key'
                }
            
            bucket = bucket or self.bucket_name
            document_text = self.get_document_from_s3(key)
            
            if document_text is None:
                return {
                    'success': False,
                    'error': 'Failed to retrieve document from S3'
                }
        
        # Extract information
        logger.info("Extracting information from document...")
        extraction_result = self.extract_information(document_text, model_id)
        
        if not extraction_result['success']:
            return extraction_result
        
        extracted_info = extraction_result['extracted_info']
        
        # Generate summary
        logger.info("Generating claim summary...")
        summary_result = self.generate_summary(
            extracted_info,
            model_id,
            policy_context
        )
        
        if not summary_result['success']:
            return {
                'success': True,  # Extraction succeeded
                'extracted_info': extracted_info,
                'validation': extraction_result['validation'],
                'summary_error': summary_result.get('error'),
                'metadata': extraction_result['metadata']
            }
        
        # Compile final result
        return {
            'success': True,
            'extracted_info': extracted_info,
            'summary': summary_result['summary'],
            'validation': extraction_result['validation'],
            'metadata': {
                'extraction': extraction_result['metadata'],
                'summary': summary_result['metadata']
            }
        }


# Example usage function
def main():
    """Example usage of the document processor."""
    processor = DocumentProcessor()
    
    # Example: Process a document from S3
    result = processor.process_document(
        key='claims/claim1.txt',
        model_id='anthropic.claude-v2'
    )
    
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
