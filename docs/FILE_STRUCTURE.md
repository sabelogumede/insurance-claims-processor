# Project File Structure

## Complete File Tree

```
insurance-claims-processor/
│
├── 📄 README.md                          # Main project documentation
├── 📄 PROJECT_SUMMARY.md                 # Project completion summary
├── 📄 requirements.txt                   # Python dependencies
├── 📄 .env.example                       # Environment configuration template
├── 📄 .gitignore                         # Git ignore rules
├── 🔧 setup.sh                          # Automated setup script (executable)
├── 🐍 main.py                           # CLI application entry point
│
├── 📁 src/                              # Source code directory
│   ├── __init__.py                      # Package initialization
│   ├── config.py                        # Configuration management
│   ├── document_processor.py            # Main processing orchestrator
│   ├── model_invoker.py                 # Amazon Bedrock API wrapper
│   ├── prompt_templates.py              # Prompt template manager
│   ├── content_validator.py             # Data validation logic
│   └── policy_kb.py                     # RAG knowledge base
│
├── 📁 data/                             # Data directory
│   └── sample_claims/                   # South African synthetic claims
│       ├── claim_motor_001.txt          # Motor vehicle accident claim
│       ├── claim_home_001.txt           # Home insurance storm damage
│       └── claim_health_001.txt         # Health insurance emergency
│
├── 📁 tests/                            # Test suite
│   ├── test_validator.py                # Unit tests for validation
│   ├── test_processor.py                # Integration tests
│   └── compare_models.py                # Model comparison & evaluation
│
└── 📁 docs/                             # Documentation
    ├── PROJECT_INSTRUCTIONS.md          # AWS assignment requirements
    ├── ARCHITECTURE.md                  # System architecture & design
    ├── QUICKSTART.md                    # Quick start guide
    ├── TESTING_GUIDE.md                 # Testing instructions
    └── EVALUATION_TEMPLATE.md           # Evaluation framework
```

## File Descriptions

### Root Level Files

| File | Purpose | Lines | Status |
|------|---------|-------|--------|
| `README.md` | Project overview, features, usage | ~400 | ✅ Complete |
| `PROJECT_SUMMARY.md` | Completion summary & achievements | ~500 | ✅ Complete |
| `requirements.txt` | Python dependencies | 10 | ✅ Complete |
| `.env.example` | Configuration template | 15 | ✅ Complete |
| `.gitignore` | Version control exclusions | 40 | ✅ Complete |
| `setup.sh` | Automated setup script | ~120 | ✅ Complete |
| `main.py` | CLI application | ~200 | ✅ Complete |

### Source Code (`src/`)

| File | Purpose | Lines | Complexity |
|------|---------|-------|------------|
| `__init__.py` | Package initialization | 3 | Simple |
| `config.py` | Configuration management | ~45 | Simple |
| `document_processor.py` | Main orchestrator | ~280 | High |
| `model_invoker.py` | Bedrock API wrapper | ~180 | Medium |
| `prompt_templates.py` | Template manager | ~100 | Simple |
| `content_validator.py` | Validation logic | ~220 | Medium |
| `policy_kb.py` | RAG knowledge base | ~250 | Medium |

**Total Source Lines**: ~1,078

### Test Suite (`tests/`)

| File | Purpose | Lines | Coverage |
|------|---------|-------|----------|
| `test_validator.py` | Unit tests | ~90 | Validation |
| `test_processor.py` | Integration tests | ~150 | End-to-end |
| `compare_models.py` | Model comparison | ~180 | Performance |

**Total Test Lines**: ~420

### Sample Data (`data/sample_claims/`)

| File | Claim Type | Amount | Length |
|------|------------|--------|--------|
| `claim_motor_001.txt` | Motor | R 45,000 | ~40 lines |
| `claim_home_001.txt` | Home | R 125,000 | ~60 lines |
| `claim_health_001.txt` | Health | R 70,700 | ~70 lines |

**Total Sample Data**: ~170 lines

### Documentation (`docs/`)

| File | Purpose | Pages | Words |
|------|---------|-------|-------|
| `PROJECT_INSTRUCTIONS.md` | Assignment details | ~8 | ~2,500 |
| `ARCHITECTURE.md` | System design | ~12 | ~3,500 |
| `QUICKSTART.md` | Getting started | ~6 | ~1,800 |
| `TESTING_GUIDE.md` | Testing instructions | ~10 | ~3,000 |
| `EVALUATION_TEMPLATE.md` | Evaluation framework | ~8 | ~2,000 |

**Total Documentation**: ~44 pages, ~12,800 words

## Project Statistics

### Code Metrics

```
Total Files:              23
Python Files:             11
Documentation Files:      6
Configuration Files:      3
Sample Data Files:        3

Total Lines of Code:      ~1,500
Test Coverage:            Major components
Documentation:            Comprehensive
```

### Component Breakdown

```
Source Code:              46% (src/)
Tests:                    18% (tests/)
Documentation:            26% (docs/)
Configuration:            5%  (root configs)
Sample Data:              5%  (data/)
```

### Language Distribution

```
Python:                   100% (implementation)
Markdown:                 Documentation
Shell Script:             Automation (setup.sh)
```

## Dependency Graph

```
main.py
  │
  ├──> src/document_processor.py
  │      │
  │      ├──> src/config.py
  │      ├──> src/model_invoker.py
  │      │      └──> src/config.py
  │      ├──> src/prompt_templates.py
  │      ├──> src/content_validator.py
  │      └──> src/policy_kb.py
  │
  └──> src/policy_kb.py

tests/test_processor.py
  │
  ├──> src/document_processor.py
  ├──> src/policy_kb.py
  └──> src/config.py

tests/compare_models.py
  │
  ├──> src/document_processor.py
  ├──> src/model_invoker.py
  └──> src/policy_kb.py

tests/test_validator.py
  │
  └──> src/content_validator.py
```

## External Dependencies

```python
# AWS Services
boto3                    # AWS SDK for Python
botocore                 # Low-level AWS interface

# Configuration
python-dotenv            # Environment variable management

# Data Processing
pyyaml                   # YAML parsing (if needed)

# Testing (optional)
pytest                   # Testing framework
pytest-asyncio           # Async test support
```

## File Size Estimates

```
Source Code:             ~50 KB
Tests:                   ~20 KB
Documentation:           ~100 KB
Sample Data:             ~15 KB
Configuration:           ~5 KB

Total Project Size:      ~190 KB
```

## Directory Purposes

### `src/` - Source Code
- Core application logic
- Reusable components
- Business logic separation

### `data/` - Sample Data
- Synthetic insurance claims
- South African context
- Multiple claim types

### `tests/` - Test Suite
- Unit tests
- Integration tests
- Performance benchmarks

### `docs/` - Documentation
- Architecture documentation
- User guides
- Evaluation templates

## Key Features by File

### `document_processor.py`
- ✅ S3 upload/download
- ✅ Information extraction
- ✅ Summary generation
- ✅ RAG integration
- ✅ Complete pipeline orchestration

### `model_invoker.py`
- ✅ Multi-model support
- ✅ Claude 2, 3, Instant
- ✅ Error handling
- ✅ Performance tracking
- ✅ Model comparison

### `content_validator.py`
- ✅ Field validation
- ✅ SA phone numbers
- ✅ SA policy numbers
- ✅ Date/email validation
- ✅ Validation reporting

### `policy_kb.py`
- ✅ 4 policy types
- ✅ Coverage information
- ✅ Exclusions
- ✅ Context formatting
- ✅ Coverage checking

### `prompt_templates.py`
- ✅ Extraction templates
- ✅ Summary templates
- ✅ RAG templates
- ✅ Validation templates
- ✅ Template management

## Future Files (Potential Extensions)

```
insurance-claims-processor/
├── src/
│   ├── api/                    # REST API (Flask/FastAPI)
│   │   ├── routes.py
│   │   └── schemas.py
│   ├── db/                     # Database layer
│   │   ├── models.py
│   │   └── repositories.py
│   └── utils/                  # Utility functions
│       ├── pii_filter.py
│       └── metrics.py
├── static/                     # Web interface
│   ├── css/
│   └── js/
├── templates/                  # HTML templates
│   └── index.html
└── deployment/                 # Deployment configs
    ├── lambda_function.py
    ├── cloudformation.yaml
    └── docker-compose.yml
```

## Maintenance Notes

### Regular Updates
- Keep AWS SDK up to date
- Monitor Bedrock model versions
- Update sample data as needed
- Refresh documentation

### Version Control
- Use semantic versioning
- Tag releases
- Maintain changelog
- Document breaking changes

### Documentation
- Keep README.md current
- Update architecture diagrams
- Refresh examples
- Document new features

---

**Last Updated**: December 1, 2025  
**Total Files**: 23  
**Project Status**: ✅ Complete
