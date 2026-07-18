"""Data ingestion Lambda function."""

import json
import boto3
import logging
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

s3 = boto3.client('s3')


def lambda_handler(event, context):
    """Process incoming data and store to S3.

    Args:
        event: Lambda event containing data and metadata
        context: Lambda context

    Returns:
        Response with status and results
    """
    try:
        logger.info(f"Received event: {json.dumps(event)}")

        # Extract data from event
        bucket = event.get('bucket')
        data = event.get('data')
        source = event.get('source', 'unknown')

        if not bucket or not data:
            return {
                'statusCode': 400,
                'body': json.dumps({'error': 'Missing bucket or data'})
            }

        # Generate S3 key with timestamp
        timestamp = datetime.now().strftime('%Y/%m/%d/%H%M%S')
        key = f"{source}/{timestamp}/data.json"

        # Upload to S3
        s3.put_object(
            Bucket=bucket,
            Key=key,
            Body=json.dumps(data),
            ContentType='application/json',
            Metadata={'source': source, 'timestamp': timestamp}
        )

        logger.info(f"Data ingested successfully to s3://{bucket}/{key}")

        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Data ingested successfully',
                'bucket': bucket,
                'key': key
            })
        }

    except Exception as e:
        logger.error(f"Error processing event: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }
