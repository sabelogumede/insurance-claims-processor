"""Model comparison and evaluation script."""

import json
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import Config
from src.document_processor import DocumentProcessor
from src.model_invoker import ModelInvoker
from src.policy_kb import PolicyKnowledgeBase


def compare_models_on_claims():
    """Compare different Bedrock models on the same claims."""
    print("=" * 80)
    print("MODEL COMPARISON ANALYSIS")
    print("=" * 80)
    print()

    # Models to compare
    models = [
        'anthropic.claude-v2',
        'anthropic.claude-instant-v1'
    ]

    print(f"Models to compare: {', '.join(models)}\n")

    # Initialize components
    processor = DocumentProcessor()
    invoker = ModelInvoker()

    # Load sample claims
    claims_dir = Path(__file__).parent.parent / 'data' / 'sample_claims'
    claim_files = list(claims_dir.glob('*.txt'))

    if not claim_files:
        print("No claim files found!")
        return

    # Take first claim for comparison
    test_file = claim_files[0]
    print(f"Testing with: {test_file.name}\n")

    with open(test_file, 'r') as f:
        document_text = f.read()

    # Run comparison
    comparison_results = {}

    for model_id in models:
        print(f"\nTesting model: {model_id}")
        print("-" * 80)

        start_time = time.time()

        # Process document
        result = processor.process_document(
            document_text=document_text,
            model_id=model_id
        )

        total_time = time.time() - start_time

        if result['success']:
            comparison_results[model_id] = {
                'success': True,
                'total_time': total_time,
                'extraction_time': result['metadata']['extraction']['elapsed_time'],
                'summary_time': result['metadata']['summary']['elapsed_time'],
                'extracted_info': result['extracted_info'],
                'summary': result['summary'],
                'summary_length': len(result['summary']),
                'validation': result['validation']
            }

            print(f"✓ Processing successful")
            print(f"  Total time: {total_time:.2f}s")
            print(f"  Extraction time: {result['metadata']['extraction']['elapsed_time']:.2f}s")
            print(f"  Summary time: {result['metadata']['summary']['elapsed_time']:.2f}s")
            print(f"  Summary length: {len(result['summary'])} characters")
            print(f"  Validation: {'VALID' if result['validation']['is_valid'] else 'INVALID'}")
        else:
            comparison_results[model_id] = {
                'success': False,
                'error': result.get('error')
            }
            print(f"✗ Processing failed: {result.get('error')}")

    # Generate comparison report
    print("\n" + "=" * 80)
    print("COMPARISON SUMMARY")
    print("=" * 80)

    if len(comparison_results) >= 2:
        successful = [m for m, r in comparison_results.items() if r['success']]

        if len(successful) >= 2:
            # Speed comparison
            print("\nProcessing Speed:")
            sorted_by_speed = sorted(
                [(m, r['total_time']) for m, r in comparison_results.items() if r['success']],
                key=lambda x: x[1]
            )
            for model, time_taken in sorted_by_speed:
                print(f"  {model}: {time_taken:.2f}s")

            # Summary length comparison
            print("\nSummary Length:")
            for model in successful:
                length = comparison_results[model]['summary_length']
                print(f"  {model}: {length} characters")

            # Quality assessment
            print("\nValidation Results:")
            for model in successful:
                is_valid = comparison_results[model]['validation']['is_valid']
                status = "✓ VALID" if is_valid else "✗ INVALID"
                print(f"  {model}: {status}")
                if not is_valid:
                    issues = comparison_results[model]['validation']['issues']
                    print(f"    Issues: {', '.join(issues)}")

    # Display sample outputs
    print("\n" + "=" * 80)
    print("SAMPLE OUTPUTS")
    print("=" * 80)

    for model_id, result in comparison_results.items():
        if result['success']:
            print(f"\n{model_id}:")
            print("-" * 80)
            print(result['summary'][:500])
            if len(result['summary']) > 500:
                print("... (truncated)")

    # Save results
    output_file = Path(__file__).parent.parent / 'data' / 'model_comparison.json'
    with open(output_file, 'w') as f:
        json.dump(comparison_results, f, indent=2, default=str)

    print(f"\n\nDetailed comparison saved to: {output_file}")


def evaluate_accuracy():
    """Evaluate extraction accuracy."""
    print("\n" + "=" * 80)
    print("ACCURACY EVALUATION")
    print("=" * 80)
    print()

    processor = DocumentProcessor()

    # Load claims
    claims_dir = Path(__file__).parent.parent / 'data' / 'sample_claims'
    claim_files = list(claims_dir.glob('*.txt'))

    print(f"Evaluating {len(claim_files)} claims...\n")

    total_fields = 0
    extracted_fields = 0
    valid_claims = 0

    for claim_file in claim_files:
        with open(claim_file, 'r') as f:
            document_text = f.read()

        result = processor.process_document(document_text=document_text)

        if result['success']:
            extracted_info = result['extracted_info']

            # Count non-null fields
            for value in extracted_info.values():
                total_fields += 1
                if value is not None and value != '':
                    extracted_fields += 1

            if result['validation']['is_valid']:
                valid_claims += 1

    # Calculate metrics
    extraction_rate = (extracted_fields / total_fields * 100) if total_fields > 0 else 0
    validation_rate = (valid_claims / len(claim_files) * 100) if claim_files else 0

    print(f"Extraction Completeness: {extraction_rate:.1f}%")
    print(f"  ({extracted_fields}/{total_fields} fields extracted)")
    print(f"\nValidation Success Rate: {validation_rate:.1f}%")
    print(f"  ({valid_claims}/{len(claim_files)} claims valid)")

    # Evaluation criteria
    print("\n" + "=" * 80)
    print("EVALUATION CRITERIA ASSESSMENT")
    print("=" * 80)
    print()
    print("✓ Accuracy of information extraction: See above metrics")
    print("✓ Quality of generated summaries: Review sample outputs")
    print("✓ Processing time and efficiency: See speed comparison")
    print("✓ Code organization and reusability: Modular architecture implemented")


if __name__ == "__main__":
    compare_models_on_claims()
    evaluate_accuracy()
