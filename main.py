"""Main application entry point for insurance claims processor."""

import argparse
import json
import logging
from pathlib import Path

from src.document_processor import DocumentProcessor
from src.policy_kb import PolicyKnowledgeBase
from src.config import Config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def process_claim_file(file_path: str, use_rag: bool = False, model_id: str = None):
    """
    Process a single claim file.

    Args:
        file_path: Path to the claim document
        use_rag: Whether to use policy context (RAG)
        model_id: Bedrock model to use
    """
    logger.info(f"Processing claim file: {file_path}")

    # Read document
    with open(file_path, 'r') as f:
        document_text = f.read()

    # Initialize processor
    processor = DocumentProcessor()

    # Get policy context if RAG is enabled
    policy_context = None
    if use_rag:
        logger.info("RAG enabled: fetching policy context...")
        kb = PolicyKnowledgeBase()
        # First, do a quick extraction to get claim type
        temp_result = processor.extract_information(document_text, model_id)
        if temp_result['success']:
            policy_context = kb.get_relevant_context(
                temp_result['extracted_info']
            )

    # Process document
    result = processor.process_document(
        document_text=document_text,
        model_id=model_id,
        policy_context=policy_context
    )

    # Display results
    if result['success']:
        print("\n" + "=" * 80)
        print("CLAIM PROCESSING RESULTS")
        print("=" * 80)

        print("\nExtracted Information:")
        print(json.dumps(result['extracted_info'], indent=2))

        print("\n" + "-" * 80)
        print("Summary:")
        print("-" * 80)
        print(result['summary'])

        print("\n" + "-" * 80)
        print("Validation:")
        print("-" * 80)
        validation = result['validation']
        print(f"Status: {'✓ VALID' if validation['is_valid'] else '✗ INVALID'}")
        if not validation['is_valid']:
            print("Issues:")
            for issue in validation['issues']:
                print(f"  - {issue}")

        print("\n" + "-" * 80)
        print("Metadata:")
        print("-" * 80)
        print(f"Model: {result['metadata']['extraction']['model_id']}")
        print(f"Extraction time: {result['metadata']['extraction']['elapsed_time']:.2f}s")
        print(f"Summary time: {result['metadata']['summary']['elapsed_time']:.2f}s")
        print(f"RAG enabled: {result['metadata']['summary']['used_policy_context']}")

        # Save results
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)

        output_file = output_dir / f"result_{Path(file_path).stem}.json"
        with open(output_file, 'w') as f:
            json.dump(result, f, indent=2, default=str)

        print(f"\nResults saved to: {output_file}")

    else:
        print(f"\n✗ Processing failed: {result.get('error')}")


def upload_to_s3(file_path: str, bucket: str = None):
    """
    Upload a claim document to S3.

    Args:
        file_path: Path to the claim document
        bucket: S3 bucket name (optional)
    """
    processor = DocumentProcessor(bucket_name=bucket)

    result = processor.upload_document(file_path)

    if result['success']:
        print(f"✓ Uploaded to {result['s3_uri']}")
    else:
        print(f"✗ Upload failed: {result['error']}")


def process_s3_claim(bucket: str, key: str, use_rag: bool = False, model_id: str = None):
    """
    Process a claim document from S3.

    Args:
        bucket: S3 bucket name
        key: S3 object key
        use_rag: Whether to use policy context (RAG)
        model_id: Bedrock model to use
    """
    processor = DocumentProcessor(bucket_name=bucket)
    kb = PolicyKnowledgeBase() if use_rag else None

    # Get policy context if RAG is enabled
    policy_context = None
    if use_rag and kb:
        logger.info("RAG enabled: fetching policy context...")
        # First, do a quick extraction to get claim type
        doc_text = processor.get_document_from_s3(key)
        if doc_text:
            temp_result = processor.extract_information(doc_text, model_id)
            if temp_result['success']:
                policy_context = kb.get_relevant_context(
                    temp_result['extracted_info']
                )

    result = processor.process_document(
        bucket=bucket,
        key=key,
        model_id=model_id,
        policy_context=policy_context
    )

    if result['success']:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(f"✗ Processing failed: {result.get('error')}")


def main():
    """Main application entry point."""
    parser = argparse.ArgumentParser(
        description='Insurance Claims Processor using Amazon Bedrock'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Process local file
    process_parser = subparsers.add_parser('process', help='Process a local claim file')
    process_parser.add_argument('file', help='Path to claim document')
    process_parser.add_argument('--rag', action='store_true', help='Enable RAG with policy context')
    process_parser.add_argument('--model', help='Bedrock model ID to use')

    # Upload to S3
    upload_parser = subparsers.add_parser('upload', help='Upload claim to S3')
    upload_parser.add_argument('file', help='Path to claim document')
    upload_parser.add_argument('--bucket', help='S3 bucket name')

    # Process from S3
    s3_parser = subparsers.add_parser('process-s3', help='Process claim from S3')
    s3_parser.add_argument('key', help='S3 object key')
    s3_parser.add_argument('--bucket', help='S3 bucket name')
    s3_parser.add_argument('--rag', action='store_true', help='Enable RAG with policy context')
    s3_parser.add_argument('--model', help='Bedrock model ID to use')

    args = parser.parse_args()

    if args.command == 'process':
        process_claim_file(args.file, args.rag, args.model)
    elif args.command == 'upload':
        upload_to_s3(args.file, args.bucket)
    elif args.command == 'process-s3':
        process_s3_claim(args.bucket or Config.S3_BUCKET_NAME, args.key, args.rag, args.model)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
