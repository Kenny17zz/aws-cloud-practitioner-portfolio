import json
import boto3
import os

# Initialize DynamoDB resource
dynamodb = boto3.resource("dynamodb")
table_name = os.environ.get("TABLE_NAME", "VisitorCount")
table = dynamodb.Table(table_name)

def lambda_handler(event, context):
    """
    Simple visitor counter Lambda.
    Increments a single item in DynamoDB and returns the new count.
    Designed for Free Tier (on-demand DynamoDB + low memory).
    """
    try:
        # Atomic increment of the visitor count
        response = table.update_item(
            Key={"id": "main"},
            UpdateExpression="ADD #count :incr",
            ExpressionAttributeNames={"#count": "count"},
            ExpressionAttributeValues={":incr": 1},
            ReturnValues="UPDATED_NEW"
        )

        count = int(response["Attributes"]["count"])

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",          # Allow CloudFront / browser
                "Access-Control-Allow-Methods": "POST,OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type"
            },
            "body": json.dumps({"count": count})
        }

    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"error": "Could not update visitor count"})
        }
