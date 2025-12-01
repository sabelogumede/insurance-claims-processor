# Quick Reference Card

## 🚀 Common Commands

### Setup & Installation
```bash
# Quick setup
./setup.sh

# Manual setup
pip install -r requirements.txt
aws configure
cp .env.example .env
```

### Process Claims
```bash
# Process local file
python main.py process data/sample_claims/claim_motor_001.txt

# Process with RAG
python main.py process data/sample_claims/claim_home_001.txt --rag

# Process with specific model
python main.py process data/sample_claims/claim_health_001.txt \
  --model anthropic.claude-instant-v1 --rag
```

### S3 Operations
```bash
# Upload to S3
python main.py upload data/sample_claims/claim_motor_001.txt

# Process from S3
python main.py process-s3 claims/claim_motor_001.txt --rag

# Create bucket
aws s3 mb s3://claim-documents-poc-xyz
```

### Testing
```bash
# Unit tests
python tests/test_validator.py

# Integration tests
python tests/test_processor.py

# Model comparison
python tests/compare_models.py
```

## 📁 Important Files

| File | Purpose |
|------|---------|
| `main.py` | CLI application |
| `src/document_processor.py` | Main processor |
| `src/policy_kb.py` | RAG knowledge base |
| `.env` | Configuration |
| `docs/QUICKSTART.md` | Getting started |

## 🔑 Environment Variables

```env
AWS_REGION=us-east-1
S3_BUCKET_NAME=claim-documents-poc-xyz
BEDROCK_MODEL_ID=anthropic.claude-v2
LOG_LEVEL=INFO
```

## 🤖 Available Models

| Model | ID | Speed | Cost | Accuracy |
|-------|-----|-------|------|----------|
| Claude 3 Sonnet | `anthropic.claude-3-sonnet-20240229-v1:0` | Medium | $$$ | High |
| Claude 2 | `anthropic.claude-v2` | Medium | $$ | Medium |
| Claude Instant | `anthropic.claude-instant-v1` | Fast | $ | Good |

## 📊 Sample Claims

| File | Type | Amount | Use Case |
|------|------|--------|----------|
| `claim_motor_001.txt` | Motor | R 45,000 | Vehicle accident |
| `claim_home_001.txt` | Home | R 125,000 | Storm damage |
| `claim_health_001.txt` | Health | R 70,700 | Emergency surgery |

## 🧪 Test Commands

```bash
# Test validator
python tests/test_validator.py

# Test all claims
python tests/test_processor.py

# Compare models
python tests/compare_models.py

# Check AWS access
aws sts get-caller-identity

# List Bedrock models
aws bedrock list-foundation-models --region us-east-1
```

## 🔍 Troubleshooting

| Issue | Solution |
|-------|----------|
| AWS credentials error | `aws configure` |
| Bedrock access denied | Enable models in console |
| S3 bucket not found | `aws s3 mb s3://bucket-name` |
| Module not found | `pip install -r requirements.txt` |
| JSON parsing error | Try Claude 3 model |

## 📈 Expected Performance

| Metric | Value |
|--------|-------|
| Extraction time | 2-4s |
| Summary time | 1-3s |
| Total time | <10s |
| Accuracy | >95% |

## 💡 Tips

1. **Use Claude Instant for testing** - cheaper, faster
2. **Enable RAG for better summaries** - includes policy context
3. **Set up billing alerts** - avoid unexpected costs
4. **Check validation reports** - ensure data quality
5. **Compare models** - find best for your use case

## 🔗 Quick Links

- [README](../README.md)
- [Architecture](ARCHITECTURE.md)
- [Quick Start](QUICKSTART.md)
- [Testing Guide](TESTING_GUIDE.md)
- [Evaluation Template](EVALUATION_TEMPLATE.md)

## 📞 Support

- Documentation: `docs/` directory
- Examples: `data/sample_claims/`
- Tests: `tests/` directory
- Issues: Check TESTING_GUIDE.md

## 🎯 Common Tasks

### Add a New Claim Type
1. Add policy info to `src/policy_kb.py`
2. Create sample claim in `data/sample_claims/`
3. Update validator if needed
4. Test with `python main.py process <file> --rag`

### Change Model
```bash
# In .env file
BEDROCK_MODEL_ID=anthropic.claude-instant-v1

# Or via CLI
python main.py process <file> --model anthropic.claude-v2
```

### View Results
```bash
# Results saved to output/ directory
ls -l output/
cat output/result_claim_motor_001.json | jq
```

## 🎓 Learning Resources

1. **AWS Bedrock Docs**: https://docs.aws.amazon.com/bedrock/
2. **Claude API**: https://docs.anthropic.com/
3. **Project Docs**: `docs/` directory

## ✅ Pre-flight Checklist

Before processing:
- [ ] AWS credentials configured
- [ ] Bedrock models enabled
- [ ] S3 bucket created
- [ ] Environment file configured
- [ ] Dependencies installed

## 🚨 Emergency Commands

```bash
# Stop all processing
Ctrl+C

# Check AWS costs
aws ce get-cost-and-usage --time-period Start=2025-12-01,End=2025-12-02 \
  --granularity DAILY --metrics UnblendedCost

# Delete S3 bucket
aws s3 rb s3://bucket-name --force

# List S3 objects
aws s3 ls s3://bucket-name/claims/
```

---

**Keep this card handy for quick reference!** 📌
