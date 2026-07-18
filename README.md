# AWS Serverless Analytics Pipeline

[![Terraform](https://img.shields.io/badge/terraform->=1.0-623CE4.svg)](https://www.terraform.io/)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![AWS](https://img.shields.io/badge/AWS-Serverless-FF9900.svg)](https://aws.amazon.com/serverless/)

Production-ready Infrastructure as Code templates for building serverless data pipelines on AWS. Deploy complete analytics infrastructures in minutes using Terraform or AWS CDK.

## ✨ Features

- **Fully Serverless**: S3 → Lambda → DynamoDB/RDS → QuickSight
- **Cost Optimized**: Pay only for what you use
- **Auto-Scaling**: Automatically handles load spikes
- **Real-time Monitoring**: CloudWatch integration with custom dashboards
- **Data Quality**: Built-in validation and error handling
- **Infrastructure as Code**: Reproducible deployments with Terraform/CDK
- **Production Ready**: Enterprise-grade security and compliance

## 🚀 Quick Start

### Prerequisites

- AWS Account with appropriate permissions
- Terraform >= 1.0 (or AWS CDK for Python)
- AWS CLI configured
- Git

### Deployment (Terraform)

```bash
# Clone the repository
git clone https://github.com/shankarece/aws-serverless-analytics-pipeline.git
cd aws-serverless-analytics-pipeline

# Copy example variables
cp terraform/environments/prod.tfvars.example terraform/environments/prod.tfvars

# Edit with your configuration
# nano terraform/environments/prod.tfvars

# Initialize Terraform
cd terraform
terraform init

# Plan deployment
terraform plan -var-file=environments/prod.tfvars

# Deploy
terraform apply -var-file=environments/prod.tfvars
```

### Deployment (AWS CDK)

```bash
# Install dependencies
pip install -r cdk/requirements.txt

# Deploy
cdk deploy --context environment=prod
```

## 📊 Architecture

```
S3 (Raw Data)
    ↓
Lambda (Data Ingestion)
    ↓
S3 (Processed Data)
    ↓
Lambda (Transformation)
    ↓
RDS/DynamoDB (Analytics Store)
    ↓
QuickSight (Visualization)
```

## 📁 Project Structure

```
aws-serverless-analytics-pipeline/
├── terraform/                    # Terraform IaC
│   ├── main.tf                  # Main configuration
│   ├── variables.tf             # Variable definitions
│   ├── lambda.tf                # Lambda functions
│   ├── rds.tf                   # Database configuration
│   ├── s3.tf                    # Storage configuration
│   └── environments/            # Environment configs
├── cdk/                         # AWS CDK alternative
│   ├── app.py                   # CDK application
│   ├── stacks/                  # CDK stacks
│   └── requirements.txt         # Python dependencies
├── lambda/                      # Lambda function code
│   ├── ingestion/              # Data ingestion
│   ├── transformation/         # Data transformation
│   ├── validation/             # Data validation
│   └── shared/                 # Shared utilities
├── docs/                       # Documentation
│   ├── architecture.md
│   ├── deployment.md
│   ├── configuration.md
│   └── troubleshooting.md
└── examples/                   # Example configurations
```

## 🛠️ Components

### 1. S3 Storage Layers

```hcl
# Raw data layer
resource "aws_s3_bucket" "raw_data" {
  bucket = "analytics-raw-${var.environment}"
  # Configuration
}

# Processed data layer
resource "aws_s3_bucket" "processed_data" {
  bucket = "analytics-processed-${var.environment}"
  # Configuration
}
```

### 2. Lambda Functions

```python
# ingestion.py
import json
import boto3

s3 = boto3.client('s3')

def lambda_handler(event, context):
    """Ingest raw data to S3"""
    bucket = event['bucket']
    key = event['key']
    data = event['data']
    
    s3.put_object(Bucket=bucket, Key=key, Body=json.dumps(data))
    
    return {
        'statusCode': 200,
        'body': json.dumps('Data ingested successfully')
    }
```

### 3. Database Configuration

```hcl
# RDS for structured data
resource "aws_db_instance" "analytics" {
  identifier     = "analytics-db-${var.environment}"
  engine         = "postgres"
  instance_class = var.db_instance_class
  allocated_storage = var.db_allocated_storage
  
  backup_retention_period = 30
  multi_az = var.environment == "prod"
}
```

### 4. Monitoring & Alerting

```python
cloudwatch = boto3.client('cloudwatch')

cloudwatch.put_metric_alarm(
    AlarmName='DataIngestionFailure',
    MetricName='Errors',
    Namespace='AWS/Lambda',
    Threshold=1,
    ComparisonOperator='GreaterThanOrEqualToThreshold',
    AlarmActions=['arn:aws:sns:...']
)
```

## 📖 Usage Examples

### Example 1: CSV to Database

```bash
# 1. Upload CSV to S3
aws s3 cp data.csv s3://analytics-raw-prod/csv/

# 2. Lambda automatically triggers
# 3. Data is processed and loaded to RDS
# 4. QuickSight connects to RDS for visualization

# Monitor progress
aws logs tail /aws/lambda/data-transformation --follow
```

### Example 2: Real-time Stream Processing

```python
# Using Kinesis for streaming data
import json
import boto3

kinesis = boto3.client('kinesis')

def put_record(stream_name, data):
    response = kinesis.put_record(
        StreamName=stream_name,
        Data=json.dumps(data),
        PartitionKey=str(data['id'])
    )
    return response
```

### Example 3: Scheduled Data Quality Checks

```hcl
resource "aws_cloudwatch_event_rule" "data_quality_check" {
  name                = "data-quality-check"
  schedule_expression = "cron(0 2 * * ? *)"  # 2 AM daily
}

resource "aws_cloudwatch_event_target" "validation_lambda" {
  rule      = aws_cloudwatch_event_rule.data_quality_check.name
  target_id = "ValidationLambda"
  arn       = aws_lambda_function.validation.arn
}
```

## 🔧 Configuration

### Environment Variables

```hcl
variable "environment" {
  type = string
  description = "Environment name"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Must be dev, staging, or prod."
  }
}

variable "data_retention_days" {
  type    = number
  default = 90
}
```

### Terraform Workspaces

```bash
# Create separate workspaces for environments
terraform workspace new prod
terraform workspace select prod
terraform apply -var-file=environments/prod.tfvars
```

## 📊 Monitoring

### CloudWatch Dashboard

```bash
# View logs
aws logs tail /aws/lambda/data-ingestion --follow

# Custom metrics
aws cloudwatch put-metric-data \
  --namespace "AnalyticsPipeline" \
  --metric-name "RecordsProcessed" \
  --value 1000
```

### Cost Monitoring

```hcl
resource "aws_budgets_budget" "analytics" {
  name       = "analytics-pipeline-budget"
  budget_type = "COST"
  limit_unit  = "USD"
  limit_value = 500

  cost_filter {
    name   = "Service"
    values = ["Amazon Lambda", "Amazon RDS", "Amazon S3"]
  }
}
```

## 🧪 Testing

```bash
# Test Lambda functions locally
sam local start-api

# Test with sample data
./tests/run_tests.sh

# Integration tests
pytest tests/integration/
```

## 🚀 Deployment Strategies

### Blue/Green Deployment

```hcl
# Current version
resource "aws_lambda_alias" "live" {
  name            = "live"
  function_name   = aws_lambda_function.current.function_name
  function_version = aws_lambda_function.current.version
}
```

### Canary Deployments

Gradually route traffic to new Lambda versions using weighted aliases.

## 📚 Documentation

- [Architecture Guide](docs/architecture.md)
- [Deployment Guide](docs/deployment.md)
- [Configuration Reference](docs/configuration.md)
- [Best Practices](docs/best_practices.md)
- [Troubleshooting](docs/troubleshooting.md)

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Add tests and documentation
4. Submit a PR

## 📄 License

MIT License - see [LICENSE](LICENSE)

## 🔗 Related Resources

- [AWS Serverless Application Model](https://aws.amazon.com/serverless/sam/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [AWS Lambda Best Practices](https://docs.aws.amazon.com/lambda/latest/dg/lambda-best-practices.html)

## 💬 Support

- GitHub Issues: [Report a bug](https://github.com/shankarece/aws-serverless-analytics-pipeline/issues)
- Discussions: [Ask questions](https://github.com/shankarece/aws-serverless-analytics-pipeline/discussions)
- Email: shankarece@gmail.com

---

**⭐ If this project helped you, please star it on GitHub!**
