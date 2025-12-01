"""Testing script for insurance claims processor."""

import json
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.document_processor import DocumentProcessor
from src.policy_kb import PolicyKnowledgeBase
from src.config import Config


def test_local_claims():
    """Test processing of local claim documents."""
    print("=" * 80)
    print("INSURANCE CLAIMS PROCESSOR - LOCAL TESTING")
    print("=" * 80)
    print()
    
    # Initialize processor and knowledge base
    processor = DocumentProcessor()
    kb = PolicyKnowledgeBase()
    
    # Path to sample claims
    claims_dir = Path(__file__).parent.parent / 'data' / 'sample_claims'
    
    if not claims_dir.exists():
        print(f"Error: Claims directory not found: {claims_dir}")
        return
    
    # Get all claim files
    claim_files = list(claims_dir.glob('*.txt'))
    
    if not claim_files:
        print(f"No claim files found in {claims_dir}")
        return
    
    print(f"Found {len(claim_files)} claim documents to process\n")
    
    results = []
    
    for claim_file in claim_files:
        print("-" * 80)
        print(f"Processing: {claim_file.name}")
        print("-" * 80)
        
        # Read document
        with open(claim_file, 'r') as f:
            document_text = f.read()
        
        # Process without RAG
        print("\n1. Processing WITHOUT policy context...")
        result_no_rag = processor.process_document(
            document_text=document_text,
            model_id=Config.BEDROCK_MODEL_ID
        )
        
        if result_no_rag['success']:
            print("✓ Extraction successful")
            print(f"  Claim Type: {result_no_rag['extracted_info'].get('claim_type')}")
            print(f"  Claimant: {result_no_rag['extracted_info'].get('claimant_name')}")
            print(f"  Amount: R {result_no_rag['extracted_info'].get('claim_amount')}")
            print(f"  Validation: {'VALID' if result_no_rag['validation']['is_valid'] else 'ISSUES FOUND'}")
            
            if not result_no_rag['validation']['is_valid']:
                print(f"  Issues: {', '.join(result_no_rag['validation']['issues'])}")
        else:
            print(f"✗ Processing failed: {result_no_rag.get('error')}")
            continue
        
        # Process with RAG
        print("\n2. Processing WITH policy context (RAG)...")
        
        # Get policy context
        policy_context = kb.get_relevant_context(result_no_rag['extracted_info'])
        
        result_with_rag = processor.process_document(
            document_text=document_text,
            model_id=Config.BEDROCK_MODEL_ID,
            policy_context=policy_context
        )
        
        if result_with_rag['success']:
            print("✓ Processing with RAG successful")
            
            # Check coverage
            coverage = kb.check_coverage(result_with_rag['extracted_info'])
            print(f"  Coverage Status: {coverage['status']}")
            print(f"  Message: {coverage['message']}")
        
        # Display summaries
        print("\n" + "=" * 80)
        print("SUMMARY WITHOUT RAG:")
        print("=" * 80)
        print(result_no_rag.get('summary', 'No summary generated'))
        
        print("\n" + "=" * 80)
        print("SUMMARY WITH RAG:")
        print("=" * 80)
        print(result_with_rag.get('summary', 'No summary generated'))
        
        print("\n" + "=" * 80)
        print("EXTRACTED INFORMATION:")
        print("=" * 80)
        print(json.dumps(result_no_rag['extracted_info'], indent=2))
        
        # Store results
        results.append({
            'file': claim_file.name,
            'without_rag': result_no_rag,
            'with_rag': result_with_rag,
            'coverage_check': coverage
        })
        
        print("\n\n")
    
    # Summary
    print("=" * 80)
    print("TESTING SUMMARY")
    print("=" * 80)
    print(f"Total claims processed: {len(results)}")
    print(f"Successful extractions: {sum(1 for r in results if r['without_rag']['success'])}")
    print(f"Valid claims: {sum(1 for r in results if r['without_rag'].get('validation', {}).get('is_valid', False))}")
    
    # Save results
    output_file = Path(__file__).parent.parent / 'data' / 'test_results.json'
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dumps(results, f, indent=2, default=str)
    
    print(f"\nDetailed results saved to: {output_file}")


if __name__ == "__main__":
    test_local_claims()
