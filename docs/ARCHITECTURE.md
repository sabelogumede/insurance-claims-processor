# Architecture Design

## System Overview

The Insurance Claims Processor is a proof-of-concept solution that automates the extraction and summarization of insurance claim documents using Amazon Bedrock's foundation models.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         AWS Cloud Environment                        │
│                                                                       │
│  ┌────────────────────┐                                             │
│  │   Amazon S3        │                                             │
│  │  ┌──────────────┐  │                                             │
│  │  │ claim-docs/  │  │                                             │
│  │  │  - Motor     │  │                                             │
│  │  │  - Home      │  │                                             │
│  │  │  - Health    │  │                                             │
│  │  └──────────────┘  │                                             │
│  └─────────┬──────────┘                                             │
│            │                                                         │
│            │ Document Retrieval                                     │
│            ▼                                                         │
│  ┌────────────────────────────────────────────────────────┐        │
│  │           Document Processing Pipeline                  │        │
│  │                                                          │        │
│  │  ┌─────────────────────────────────────────────────┐   │        │
│  │  │  1. Document Ingestion                          │   │        │
│  │  │     - S3 retrieval                              │   │        │
│  │  │     - Text extraction                           │   │        │
│  │  └────────────────┬────────────────────────────────┘   │        │
│  │                   │                                     │        │
│  │                   ▼                                     │        │
│  │  ┌─────────────────────────────────────────────────┐   │        │
│  │  │  2. Information Extraction                      │   │        │
│  │  │     ┌──────────────────────────────┐            │   │        │
│  │  │     │  Prompt Template Manager     │            │   │        │
│  │  │     │  - Extraction prompts        │            │   │        │
│  │  │     │  - Validation prompts        │            │   │        │
│  │  │     └──────────────────────────────┘            │   │        │
│  │  │               │                                  │   │        │
│  │  │               ▼                                  │   │        │
│  │  │     ┌──────────────────────────────┐            │   │        │
│  │  │     │   Amazon Bedrock             │◄───────────┼───┼────┐   │
│  │  │     │   - Claude 3 Sonnet          │            │   │    │   │
│  │  │     │   - Claude 2                 │            │   │    │   │
│  │  │     │   - Claude Instant           │            │   │    │   │
│  │  │     └──────────────────────────────┘            │   │    │   │
│  │  │               │                                  │   │    │   │
│  │  │               ▼                                  │   │    │   │
│  │  │     Extracted Structured Data                    │   │    │   │
│  │  └────────────────┬────────────────────────────────┘   │    │   │
│  │                   │                                     │    │   │
│  │                   ▼                                     │    │   │
│  │  ┌─────────────────────────────────────────────────┐   │    │   │
│  │  │  3. Content Validation                          │   │    │   │
│  │  │     - Field completeness check                  │   │    │   │
│  │  │     - Format validation (dates, amounts, etc.)  │   │    │   │
│  │  │     - SA-specific validation (phone, policy #)  │   │    │   │
│  │  └────────────────┬────────────────────────────────┘   │    │   │
│  │                   │                                     │    │   │
│  │                   ▼                                     │    │   │
│  │  ┌─────────────────────────────────────────────────┐   │    │   │
│  │  │  4. RAG Enhancement (Optional)                  │   │    │   │
│  │  │     ┌──────────────────────────────┐            │   │    │   │
│  │  │     │  Policy Knowledge Base       │            │   │    │   │
│  │  │     │  - Motor policy rules        │            │   │    │   │
│  │  │     │  - Home policy rules         │            │   │    │   │
│  │  │     │  - Health policy rules       │            │   │    │   │
│  │  │     │  - Coverage checks           │            │   │    │   │
│  │  │     └──────────────────────────────┘            │   │    │   │
│  │  │               │                                  │   │    │   │
│  │  │               ▼                                  │   │    │   │
│  │  │     Policy Context for Claim Type               │   │    │   │
│  │  └────────────────┬────────────────────────────────┘   │    │   │
│  │                   │                                     │    │   │
│  │                   ▼                                     │    │   │
│  │  ┌─────────────────────────────────────────────────┐   │    │   │
│  │  │  5. Summary Generation                          │   │    │   │
│  │  │     - Combine extracted info + policy context   │   │    │   │
│  │  │     - Generate professional summary             │───┼────┘   │
│  │  │     - Add recommendation                        │   │        │
│  │  └────────────────┬────────────────────────────────┘   │        │
│  │                   │                                     │        │
│  └───────────────────┼─────────────────────────────────────┘        │
│                      │                                               │
│                      ▼                                               │
│  ┌────────────────────────────────────────────────────────┐        │
│  │           Output Generation                             │        │
│  │   - Structured JSON with extracted fields               │        │
│  │   - Professional summary text                           │        │
│  │   - Validation report                                   │        │
│  │   - Processing metadata                                 │        │
│  └────────────────────────────────────────────────────────┘        │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Document Storage (Amazon S3)
- **Purpose**: Centralized document repository
- **Structure**: 
  - Bucket: `claim-documents-poc-<initials>`
  - Prefix: `claims/`
- **Access**: IAM role-based access

### 2. Document Processor (`DocumentProcessor`)
**Responsibilities:**
- Upload documents to S3
- Retrieve documents from S3
- Orchestrate extraction pipeline
- Coordinate summary generation
- Aggregate results

**Key Methods:**
- `upload_document()` - Upload to S3
- `get_document_from_s3()` - Retrieve from S3
- `extract_information()` - Extract structured data
- `generate_summary()` - Create claim summary
- `process_document()` - Complete pipeline

### 3. Foundation Model Integration (Amazon Bedrock)

**Selected Models:**

#### Primary: Claude 3 Sonnet
- **Use Case**: Production extraction and summarization
- **Strengths**: Best accuracy, structured output
- **Speed**: Moderate
- **Cost**: Higher

#### Secondary: Claude 2
- **Use Case**: Alternative for extraction
- **Strengths**: Good balance of speed/accuracy
- **Speed**: Moderate
- **Cost**: Moderate

#### Testing: Claude Instant
- **Use Case**: Development and testing
- **Strengths**: Fast, cost-effective
- **Speed**: Fast
- **Cost**: Lower

### 4. Prompt Template Manager
**Purpose**: Centralized prompt management

**Templates:**
- `extract_info` - Structured field extraction
- `generate_summary` - Basic summary
- `generate_summary_with_policy` - RAG-enhanced summary
- `validate_claim` - Claim validation

**Benefits:**
- Consistency across invocations
- Easy prompt iteration
- Version control for prompts

### 5. Model Invoker
**Purpose**: Abstract Bedrock API interactions

**Features:**
- Multi-model support
- Automatic request formatting
- Response parsing
- Error handling
- Performance metrics

### 6. Content Validator
**Purpose**: Ensure data quality

**Validations:**
- Required field completeness
- South African policy number format
- SA phone number format (27/0 prefix)
- Date format (YYYY-MM-DD)
- Email format
- Claim amount validation
- Claim type validation

### 7. Policy Knowledge Base (RAG Component)
**Purpose**: Provide context for better summaries

**Knowledge Categories:**
- **Motor**: Coverage, exclusions, excess
- **Home**: Building/contents, storm damage
- **Health**: Hospitalization, specialists
- **Life**: Death benefits, waiting periods

**Functions:**
- `get_policy_info()` - Get policy rules
- `get_relevant_context()` - Format for RAG
- `check_coverage()` - Preliminary coverage check

## Data Flow

### Without RAG:
```
Document → Extract Info → Validate → Generate Summary → Output
```

### With RAG:
```
Document → Extract Info → Validate → Fetch Policy Context → 
  Generate Enhanced Summary → Output
```

## Processing Workflow

1. **Input**: Claim document (text file)
2. **Extraction**: 
   - Parse document with Bedrock
   - Extract structured fields
   - Return JSON
3. **Validation**:
   - Check required fields
   - Validate formats
   - Report issues
4. **RAG Enhancement** (optional):
   - Identify claim type
   - Retrieve relevant policies
   - Format context
5. **Summary Generation**:
   - Combine extraction + context
   - Generate professional summary
   - Add recommendations
6. **Output**: 
   - JSON with all results
   - Save to file system
   - Display to user

## Integration Points

### AWS Services Used:
- **S3**: Document storage
- **Bedrock**: AI/ML processing
- **IAM**: Access control

### Python Libraries:
- **boto3**: AWS SDK
- **python-dotenv**: Configuration
- **json**: Data handling

## Security Considerations

1. **Credentials**: Environment variables, never hardcoded
2. **S3 Access**: IAM roles with least privilege
3. **Data Privacy**: Synthetic data for testing only
4. **Bedrock Access**: Region-specific, model-specific permissions

## Scalability

**Current Implementation**: Single-threaded, local processing

**Future Enhancements**:
- Batch processing with Lambda
- SQS for async processing
- DynamoDB for results storage
- API Gateway for web interface
- CloudWatch for monitoring

## Cost Optimization

1. **Use Claude Instant for development**
2. **Batch similar claims together**
3. **Cache extraction results**
4. **Set CloudWatch alarms**
5. **Regular S3 lifecycle policies**

## Performance Metrics

### Target Performance:
- **Extraction**: < 5 seconds per document
- **Summary**: < 3 seconds
- **Total**: < 10 seconds per claim
- **Accuracy**: > 95% field extraction
- **Validation**: 100% format checking

## Error Handling

1. **S3 Errors**: Retry with exponential backoff
2. **Bedrock Throttling**: Queue and retry
3. **Invalid JSON**: Regex extraction fallback
4. **Missing Fields**: Report in validation
5. **Network Issues**: Local caching

## Monitoring

### Logged Metrics:
- Processing time per stage
- Model invocation count
- Validation pass/fail rate
- Error types and frequency

### CloudWatch Integration (Future):
- Custom metrics
- Alarms for failures
- Dashboard for insights
