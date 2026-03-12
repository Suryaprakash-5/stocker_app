import boto3
from botocore.exceptions import ClientError
import time

def create_tables():
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    
    tables = [
        {
            'TableName': 'StockerUsers',
            'KeySchema': [{'AttributeName': 'UserID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'UserID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        },
        {
            'TableName': 'StockerOrders',
            'KeySchema': [{'AttributeName': 'OrderID', 'KeyType': 'HASH'}],
            'AttributeDefinitions': [{'AttributeName': 'OrderID', 'AttributeType': 'S'}],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        },
        {
            'TableName': 'StockerPortfolio',
            'KeySchema': [
                {'AttributeName': 'UserID', 'KeyType': 'HASH'},
                {'AttributeName': 'StockSymbol', 'KeyType': 'RANGE'}
            ],
            'AttributeDefinitions': [
                {'AttributeName': 'UserID', 'AttributeType': 'S'},
                {'AttributeName': 'StockSymbol', 'AttributeType': 'S'}
            ],
            'ProvisionedThroughput': {'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        }
    ]

    for table_config in tables:
        try:
            print(f"Creating table {table_config['TableName']}...")
            table = dynamodb.create_table(**table_config)
            table.wait_until_exists()
            print(f"Table {table_config['TableName']} created successfully.")
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                print(f"Table {table_config['TableName']} already exists.")
            else:
                print(f"Error creating table {table_config['TableName']}: {e}")

if __name__ == "__main__":
    create_tables()
