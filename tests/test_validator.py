"""Test cases for content validator."""

import sys
from pathlib import Path

# Add parent directory to path before importing local modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.content_validator import ContentValidator  # noqa: E402


def test_sa_phone_validation():
    """Test South African phone number validation."""
    validator = ContentValidator()

    test_cases = [
        ("+27823456789", True),
        ("0823456789", True),
        ("+27 82 345 6789", True),
        ("082-345-6789", True),
        ("123456", False),
        ("+1234567890", False),
    ]

    print("Testing SA Phone Number Validation:")
    for phone, expected in test_cases:
        result = validator._validate_sa_phone(phone)
        status = "✓" if result == expected else "✗"
        print(f"  {status} {phone}: {result}")


def test_policy_number_validation():
    """Test policy number validation."""
    validator = ContentValidator()

    test_cases = [
        ("ZA12345678", True),
        ("ZAHLTH456789", True),
        ("ABC", False),
        ("12345", False),
    ]

    print("\nTesting Policy Number Validation:")
    for policy, expected in test_cases:
        result = validator._validate_policy_number(policy)
        status = "✓" if result == expected else "✗"
        print(f"  {status} {policy}: {result}")


def test_claim_validation():
    """Test complete claim validation."""
    validator = ContentValidator()

    # Valid claim
    valid_claim = {
        "claimant_name": "Thabo Mthembu",
        "policy_number": "ZA12345678",
        "incident_date": "2025-10-15",
        "claim_amount": "45000",
        "incident_description": "Motor vehicle accident",
        "claim_type": "Motor",
        "contact_number": "+27823456789",
        "email": "thabo@example.com"
    }

    # Invalid claim (missing fields)
    invalid_claim = {
        "claimant_name": "Test Name",
        "claim_amount": "invalid"
    }

    print("\nTesting Complete Claim Validation:")

    print("\n  Valid Claim:")
    is_valid, issues = validator.validate_claim(valid_claim)
    print(f"    Status: {'✓ VALID' if is_valid else '✗ INVALID'}")
    if issues:
        for issue in issues:
            print(f"      - {issue}")

    print("\n  Invalid Claim:")
    is_valid, issues = validator.validate_claim(invalid_claim)
    print(f"    Status: {'✓ VALID' if is_valid else '✗ INVALID'}")
    if issues:
        for issue in issues:
            print(f"      - {issue}")


if __name__ == "__main__":
    test_sa_phone_validation()
    test_policy_number_validation()
    test_claim_validation()
