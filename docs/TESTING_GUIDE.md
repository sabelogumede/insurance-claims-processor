# Insurance Claims Processor - Testing Guide

## Overview

This guide provides comprehensive testing instructions for the Insurance Claims Processor POC.

## Prerequisites

- Python 3.8+ installed
- AWS credentials configured
- Amazon Bedrock access enabled
- Dependencies installed (`pip install -r requirements.txt`)

## Test Structure

```
tests/
├── test_processor.py      # End-to-end processing tests
├── compare_models.py      # Model comparison and evaluation
└── test_validator.py      # Unit tests for validation
```

## Running Tests

### 1. Unit Tests - Validator

Tests the content validation logic without requiring AWS access.

```bash
python tests/test_validator.py
```

**What it tests:**
- South African phone number validation
- Policy number format validation
- Email validation
- Claim data completeness
- Field format validation

**Expected output:**
```
Testing SA Phone Number Validation:
  ✓ +27823456789: True
  ✓ 0823456789: True
  ...

Testing Policy Number Validation:
  ✓ ZA12345678: True
  ...
```

### 2. Integration Tests - Local Processing

Tests the complete processing pipeline with local files (no S3).

```bash
python tests/test_processor.py
```

**What it tests:**
- Document text extraction
- Information extraction with Bedrock
- Summary generation
- RAG enhancement with policy context
- Validation of extracted data
- Processing all sample claims

**Expected output:**
```
================================================================================
INSURANCE CLAIMS PROCESSOR - LOCAL TESTING
================================================================================

Found 3 claim documents to process

Processing: claim_motor_001.txt
...
✓ Extraction successful
  Claim Type: Motor
  Claimant: Thabo Mthembu
  Amount: R 45000
  Validation: VALID
```

**Requirements:**
- AWS credentials configured
- Amazon Bedrock access
- Models enabled in us-east-1

### 3. Model Comparison Tests

Compares performance across different Bedrock models.

```bash
python tests/compare_models.py
```

**What it tests:**
- Processing speed comparison
- Extraction accuracy comparison
- Summary quality comparison
- Cost-effectiveness analysis
- Model-specific strengths/weaknesses

**Expected output:**
```
================================================================================
MODEL COMPARISON ANALYSIS
================================================================================

Testing with: claim_motor_001.txt

Testing model: anthropic.claude-v2
...
✓ Processing successful
  Total time: 4.23s
  Extraction time: 2.45s
  Summary time: 1.78s
```

### 4. Manual Testing - Main Application

Test the CLI application with different commands.

#### Process Local File

```bash
python main.py process data/sample_claims/claim_motor_001.txt
```

#### Process with RAG

```bash
python main.py process data/sample_claims/claim_home_001.txt --rag
```

#### Specify Model

```bash
python main.py process data/sample_claims/claim_health_001.txt \
  --model anthropic.claude-instant-v1 \
  --rag
```

#### Upload to S3

```bash
python main.py upload data/sample_claims/claim_motor_001.txt
```

#### Process from S3

```bash
python main.py process-s3 claims/claim_motor_001.txt --rag
```

## Test Cases

### Test Case 1: Motor Insurance Claim

**File**: `data/sample_claims/claim_motor_001.txt`

**Expected Extraction:**
```json
{
  "claimant_name": "Thabo Mthembu",
  "policy_number": "ZA12345678",
  "incident_date": "2025-10-15",
  "claim_amount": "45000",
  "incident_description": "Vehicle collision on N1 Highway...",
  "incident_location": "N1 Highway, Johannesburg, Gauteng",
  "contact_number": "+27 82 456 7890",
  "email": "thabo.mthembu@example.co.za",
  "claim_type": "Motor"
}
```

**Validation**: Should pass all validations

**Summary**: Should mention:
- Claim details
- Incident description
- Policy coverage for motor accidents
- Recommendation for processing

### Test Case 2: Home Insurance Claim

**File**: `data/sample_claims/claim_home_001.txt`

**Expected Extraction:**
```json
{
  "claimant_name": "Nomsa Khumalo",
  "policy_number": "ZA87654321HOM",
  "incident_date": "2025-11-20",
  "claim_amount": "125000",
  "incident_description": "Storm damage - tree fell through roof...",
  "incident_location": "45 Jacaranda Street, Sandton, Johannesburg",
  "contact_number": "+27 71 987 6543",
  "email": "nomsa.khumalo@example.co.za",
  "claim_type": "Home"
}
```

**Validation**: Should pass all validations

**Summary with RAG**: Should mention:
- Storm damage coverage
- Emergency repair benefits
- Structural and contents coverage
- Recommendation considering policy limits

### Test Case 3: Health Insurance Claim

**File**: `data/sample_claims/claim_health_001.txt`

**Expected Extraction:**
```json
{
  "claimant_name": "Dr. Sipho Ndlovu",
  "policy_number": "ZAHLTH456789",
  "incident_date": "2025-11-25",
  "claim_amount": "70700",
  "incident_description": "Emergency appendectomy...",
  "incident_location": "Groote Schuur Hospital, Cape Town",
  "contact_number": "+27 83 765 4321",
  "email": "sipho.ndlovu@example.co.za",
  "claim_type": "Health"
}
```

**Validation**: Should pass all validations

**Summary with RAG**: Should mention:
- Pre-authorization status
- Surgery coverage
- Hospital accommodation
- Medical necessity

## Performance Benchmarks

### Target Metrics

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Extraction Accuracy | > 95% | Run test_processor.py |
| Processing Time | < 10s | Check metadata in output |
| Validation Success | > 90% | Review validation reports |
| Summary Quality | 4/5 | Manual review |

### Measuring Performance

1. **Extraction Accuracy**:
   ```bash
   python tests/test_processor.py | grep "Extraction"
   ```

2. **Processing Time**:
   ```bash
   python tests/compare_models.py
   ```

3. **Validation Rate**:
   Review test output for validation status

4. **Summary Quality**:
   Manual review using EVALUATION_TEMPLATE.md

## Troubleshooting

### Common Issues

#### 1. AWS Credentials Error

**Error**: `Unable to locate credentials`

**Solution**:
```bash
aws configure
# Enter your AWS Access Key ID and Secret Access Key
```

#### 2. Bedrock Access Denied

**Error**: `AccessDeniedException` when invoking models

**Solution**:
- Go to AWS Console → Bedrock → Model access
- Request access to Claude models
- Wait for approval (usually instant)
- Ensure you're using us-east-1 region

#### 3. Model Not Found

**Error**: `ValidationException: The provided model identifier is invalid`

**Solution**:
- Check available models:
  ```bash
  aws bedrock list-foundation-models --region us-east-1 \
    --query 'modelSummaries[?contains(modelId, `claude`)].modelId'
  ```
- Update model ID in config or command

#### 4. S3 Bucket Not Found

**Error**: `NoSuchBucket`

**Solution**:
```bash
# Create the bucket
aws s3 mb s3://claim-documents-poc-<your-initials>

# Update .env file
# S3_BUCKET_NAME=claim-documents-poc-<your-initials>
```

#### 5. JSON Parsing Error

**Error**: `Invalid JSON output`

**Possible causes**:
- Model returned text instead of JSON
- Model wrapped JSON in markdown code blocks

**Solution**:
- The ContentValidator attempts to extract JSON automatically
- If persistent, try a different model (Claude 3 is more reliable)

## Test Data

### Creating Additional Test Claims

To create more test claims:

1. Use the template structure from existing claims
2. Include all required fields:
   - claimant_name
   - policy_number
   - incident_date
   - claim_amount
   - incident_description
   - claim_type
   - contact_number
   - email
   - incident_location

3. Save in `data/sample_claims/` directory

4. Run tests again to include new claims

### South African Context

Ensure test data includes:
- SA phone numbers (+27 or 0 prefix)
- SA locations (cities, provinces)
- ZAR currency amounts
- SA policy number formats

## Evaluation Criteria

Use `docs/EVALUATION_TEMPLATE.md` to formally evaluate:

1. **Accuracy of Information Extraction**
   - Field-by-field accuracy
   - SA-specific validation
   
2. **Quality of Generated Summaries**
   - With and without RAG
   - Professional tone
   - Actionability

3. **Processing Time and Efficiency**
   - Per-phase timing
   - Model comparison
   - Throughput analysis

4. **Code Organization and Reusability**
   - Architecture assessment
   - Extensibility
   - Documentation

## Continuous Testing

### Pre-commit Checklist

Before committing changes:

- [ ] Run unit tests: `python tests/test_validator.py`
- [ ] Run integration tests: `python tests/test_processor.py`
- [ ] Verify no errors in output
- [ ] Check processing times are acceptable
- [ ] Review summary quality manually

### Regression Testing

When modifying prompts or models:

1. Run full test suite
2. Compare results with previous run
3. Document any changes in accuracy/performance
4. Update evaluation template

## Automated Testing (Future)

To set up automated testing with pytest:

```bash
pip install pytest pytest-asyncio

# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/
```

## Reporting Issues

When reporting issues, include:

1. Full error message
2. Command that caused the error
3. Sample input (if applicable)
4. AWS region and model ID used
5. Python version
6. Contents of relevant log files

## Next Steps

After completing testing:

1. Fill out `docs/EVALUATION_TEMPLATE.md`
2. Document findings
3. Create performance baseline
4. Share results on social media with #awsexamprep
5. Consider production enhancements from PROJECT_INSTRUCTIONS.md
