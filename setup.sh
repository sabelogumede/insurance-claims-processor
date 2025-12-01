#!/bin/bash

# Setup script for Insurance Claims Processor POC

echo "========================================="
echo "Insurance Claims Processor Setup"
echo "========================================="
echo ""

# Check for Python
echo "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "✓ Found Python $PYTHON_VERSION"
echo ""

# Check for AWS CLI
echo "Checking AWS CLI installation..."
if ! command -v aws &> /dev/null; then
    echo "❌ AWS CLI is not installed. Please install AWS CLI."
    echo "   Visit: https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
    exit 1
fi

AWS_VERSION=$(aws --version)
echo "✓ Found $AWS_VERSION"
echo ""

# Check AWS credentials
echo "Checking AWS credentials..."
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS credentials not configured."
    echo "   Run: aws configure"
    exit 1
fi

AWS_IDENTITY=$(aws sts get-caller-identity --query 'Arn' --output text)
echo "✓ AWS credentials configured"
echo "  Identity: $AWS_IDENTITY"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "  Virtual environment already exists"
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Setup environment file
if [ ! -f ".env" ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo "✓ .env file created"
    echo "  ⚠️  Please update .env with your settings"
else
    echo "✓ .env file already exists"
fi
echo ""

# Prompt for S3 bucket creation
echo "========================================="
echo "S3 Bucket Setup"
echo "========================================="
echo ""
read -p "Enter your initials for S3 bucket name (e.g., 'xyz'): " INITIALS

if [ -z "$INITIALS" ]; then
    echo "❌ No initials provided. Skipping S3 bucket creation."
else
    BUCKET_NAME="claim-documents-poc-$INITIALS"
    echo "Creating S3 bucket: $BUCKET_NAME"
    
    if aws s3 ls "s3://$BUCKET_NAME" 2>&1 | grep -q 'NoSuchBucket'; then
        aws s3 mb "s3://$BUCKET_NAME"
        if [ $? -eq 0 ]; then
            echo "✓ S3 bucket created: $BUCKET_NAME"
            
            # Update .env file
            if [ -f ".env" ]; then
                sed -i.bak "s/S3_BUCKET_NAME=.*/S3_BUCKET_NAME=$BUCKET_NAME/" .env
                echo "✓ Updated .env with bucket name"
            fi
        else
            echo "❌ Failed to create S3 bucket"
        fi
    else
        echo "✓ S3 bucket already exists: $BUCKET_NAME"
    fi
fi
echo ""

# Create output directory
echo "Creating output directories..."
mkdir -p output
mkdir -p data/processed
echo "✓ Output directories created"
echo ""

# Check Bedrock access
echo "========================================="
echo "Checking Amazon Bedrock Access"
echo "========================================="
echo ""
echo "Checking Bedrock model access..."
if aws bedrock list-foundation-models --region us-east-1 &> /dev/null; then
    echo "✓ Amazon Bedrock is accessible"
    echo ""
    echo "Available Claude models:"
    aws bedrock list-foundation-models \
        --region us-east-1 \
        --by-provider anthropic \
        --query 'modelSummaries[?contains(modelId, `claude`)].modelId' \
        --output text
else
    echo "⚠️  Unable to access Amazon Bedrock"
    echo "   Make sure:"
    echo "   1. Your AWS account has Bedrock access"
    echo "   2. You've enabled models in the Bedrock console"
    echo "   3. Your region supports Bedrock (us-east-1 recommended)"
fi
echo ""

# Setup complete
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your AWS configuration"
echo "2. Enable Amazon Bedrock models in AWS Console:"
echo "   https://console.aws.amazon.com/bedrock/"
echo "3. Test the installation:"
echo "   python tests/test_processor.py"
echo ""
echo "Quick test:"
echo "  python main.py process data/sample_claims/claim_motor_001.txt"
echo ""
echo "For more information, see docs/QUICKSTART.md"
echo ""
