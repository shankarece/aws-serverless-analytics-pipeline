"""Data transformation Lambda function."""

import json
import boto3
import logging
import pandas as pd
from io import StringIO

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client('s3')


def lambda_handler(event, context):
    """Transform raw data from S3.

    Args:
        event: S3 event containing bucket and key
        context: Lambda context

    Returns:
        Response with transformation status
    """
    try:
        logger.info(f"Processing event: {json.dumps(event)}")

        # Get bucket and key from S3 event
        bucket = event['Records'][0]['s3']['bucket']['name']
        key = event['Records'][0]['s3']['object']['key']

        logger.info(f"Processing s3://{bucket}/{key}")

        # Read raw data
        response = s3.get_object(Bucket=bucket, Key=key)
        data = json.loads(response['Body'].read().decode('utf-8'))

        # Transform data
        transformed_data = transform_data(data)

        # Save transformed data
        output_key = key.replace('raw', 'processed')
        s3.put_object(
            Bucket=bucket,
            Key=output_key,
            Body=json.dumps(transformed_data),
            ContentType='application/json'
        )

        logger.info(f"Transformation completed. Output: s3://{bucket}/{output_key}")

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Transformation completed',
                'inputKey': key,
                'outputKey': output_key,
                'recordCount': len(transformed_data)
            })
        }

    except Exception as e:
        logger.error(f"Transformation error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }


def transform_data(data):
    """Apply transformation logic to data.

    Args:
        data: Raw data to transform

    Returns:
        Transformed data
    """
    # Example transformation: ensure data is list
    if isinstance(data, dict):
        data = [data]

    # Add processing timestamp and normalize fields
    transformed = []
    for record in data:
        transformed_record = {
            'id': record.get('id'),
            'value': float(record.get('value', 0)),
            'processed_at': pd.Timestamp.now().isoformat(),
            **{k: v for k, v in record.items() if k not in ['id', 'value']}
        }
        transformed.append(transformed_record)

    return transformed
