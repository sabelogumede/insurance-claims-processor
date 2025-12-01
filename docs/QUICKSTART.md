# Quick Start Guide

## Installation

1. Clone the repository and navigate to the project directory:
```bash
cd insurance-claims-processor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure AWS credentials:
```bash
aws configure
```

4. Copy and update environment variables:
```bash
cp .env.example .env
# Edit .env with your settings
```

5. Create S3 bucket:
```bash
aws s3 mb s3://claim-documents-poc-<your-initials>
```

## Usage

### Process a local claim file

```bash
python main.py process data/sample_claims/claim_motor_001.txt
```

### Process with RAG (policy context)

```bash
python main.py process data/sample_claims/claim_motor_001.txt --rag
```

### Upload claim to S3

```bash
python main.py upload data/sample_claims/claim_motor_001.txt
```

### Process claim from S3

```bash
python main.py process-s3 claims/claim_motor_001.txt --rag
```

### Run tests

```bash
# Test all sample claims locally
python tests/test_processor.py

# Compare different models
python tests/compare_models.py
```

## Sample Claims

The project includes three South African synthetic insurance claim documents:

- `claim_motor_001.txt` - Motor vehicle accident claim
- `claim_home_001.txt` - Home insurance claim (storm damage)
- `claim_health_001.txt` - Health insurance claim (appendectomy)

## Architecture

```
┌─────────────┐
│   S3 Bucket │
│  (Documents)│
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│  Document Processor     │
│  ┌──────────────────┐   │
│  │ Extract Info     │   │
│  │ (Bedrock)        │   │
│  └────────┬─────────┘   │
│           │             │
│           ▼             │
│  ┌──────────────────┐   │
│  │ Policy KB (RAG)  │   │
│  └────────┬─────────┘   │
│           │             │
│           ▼             │
│  ┌──────────────────┐   │
│  │ Generate Summary │   │
│  │ (Bedrock)        │   │
│  └──────────────────┘   │
└─────────────────────────┘
       │
       ▼
┌──────────────┐
│ Structured   │
│ Output       │
└──────────────┘
```

## Key Components

### 1. Document Processor (`src/document_processor.py`)
Main orchestrator that handles document retrieval, extraction, and summary generation.

### 2. Model Invoker (`src/model_invoker.py`)
Handles all interactions with Amazon Bedrock models.

### 3. Prompt Template Manager (`src/prompt_templates.py`)
Manages reusable prompt templates for different tasks.

### 4. Content Validator (`src/content_validator.py`)
Validates extracted information and checks for completeness.

### 5. Policy Knowledge Base (`src/policy_kb.py`)
Simple RAG component containing insurance policy information.

## Available Models

- `anthropic.claude-v2` - More accurate, slower
- `anthropic.claude-instant-v1` - Faster, less expensive
- `anthropic.claude-3-sonnet-20240229-v1:0` - Latest Claude 3

## Example Output

```json
{
  "success": true,
  "extracted_info": {
    "claimant_name": "Thabo Mthembu",
    "policy_number": "ZA12345678",
    "incident_date": "2025-10-15",
    "claim_amount": "45000",
    "incident_description": "Vehicle collision on N1 Highway",
    "claim_type": "Motor"
  },
  "summary": "A comprehensive professional summary...",
  "validation": {
    "is_valid": true,
    "issues": []
  }
}
```

## Troubleshooting

### Bedrock Access
Ensure your AWS account has access to Amazon Bedrock and the required models are enabled.

### Authentication Errors
Verify your AWS credentials are correctly configured:
```bash
aws sts get-caller-identity
```

### Missing Dependencies
Reinstall requirements:
```bash
pip install -r requirements.txt --upgrade
```

## Cost Management

- Set up billing alerts in AWS Console
- Use `anthropic.claude-instant-v1` for testing (lower cost)
- Monitor usage in CloudWatch
- Clean up S3 objects after testing

## Next Steps

1. Review [PROJECT_INSTRUCTIONS.md](docs/PROJECT_INSTRUCTIONS.md) for detailed assignment requirements
2. Test with your own claim documents
3. Experiment with different models
4. Enhance the RAG component with more policy information
5. Add a web interface (Flask/FastAPI)
