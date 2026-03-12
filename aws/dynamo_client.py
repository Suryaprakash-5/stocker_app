import boto3
from botocore.exceptions import ClientError
from config import Config
import uuid
import time
from werkzeug.security import generate_password_hash, check_password_hash

class MockTable:
    def __init__(self, name):
        self.name = name
        self.data = {}

    def _get_storage_key(self, Item):
        # Support composite keys for Portfolio (UserID, StockSymbol)
        if 'UserID' in Item and 'StockSymbol' in Item:
            return (Item['UserID'], Item['StockSymbol'])
        return Item.get('UserID') or Item.get('OrderID') or Item.get('StockSymbol')

    def put_item(self, Item, ConditionExpression=None):
        key = self._get_storage_key(Item)
        self.data[key] = Item
        return {}

    def get_item(self, Key):
        key = self._get_storage_key(Key)
        return {'Item': self.data.get(key, {})}

    def query(self, KeyConditionExpression, ExpressionAttributeValues):
        # Semi-intelligent mock query for UserID
        user_id = ExpressionAttributeValues.get(':u')
        items = [v for v in self.data.values() if v.get('UserID') == user_id]
        return {'Items': items}

    def scan(self, FilterExpression=None, ExpressionAttributeValues=None):
        # Semi-intelligent mock scan for Email or UserID
        items = list(self.data.values())
        if ExpressionAttributeValues:
            if ':e' in ExpressionAttributeValues:
                email = ExpressionAttributeValues[':e']
                items = [v for v in items if v.get('Email') == email]
            elif ':u' in ExpressionAttributeValues:
                user_id = ExpressionAttributeValues[':u']
                items = [v for v in items if v.get('UserID') == user_id]
        return {'Items': items}

class DynamoClient:
    def __init__(self):
        try:
            self.dynamodb = boto3.resource('dynamodb', region_name=Config.AWS_REGION)
            # Try to access a table to check if credentials work
            self.users_table = self.dynamodb.Table(Config.USERS_TABLE)
            self.orders_table = self.dynamodb.Table(Config.ORDERS_TABLE)
            self.portfolio_table = self.dynamodb.Table(Config.PORTFOLIO_TABLE)
            # Trigger a lazy load check
            self.users_table.table_status
        except Exception as e:
            print(f"AWS Credentials not found or invalid. Falling back to Local Mock: {e}")
            self.users_table = MockTable(Config.USERS_TABLE)
            self.orders_table = MockTable(Config.ORDERS_TABLE)
            self.portfolio_table = MockTable(Config.PORTFOLIO_TABLE)

    # User Auth Operations
    def register_user(self, username, email, password):
        user_id = str(uuid.uuid4())
        password_hash = generate_password_hash(password)
        try:
            self.users_table.put_item(
                Item={
                    'UserID': user_id,
                    'Username': username,
                    'Email': email,
                    'PasswordHash': password_hash,
                    'CreatedAt': int(time.time())
                },
                ConditionExpression='attribute_not_exists(Username)' # Simple check if user exists
            )
            return {'success': True, 'user_id': user_id}
        except ClientError as e:
            return {'success': False, 'error': str(e)}

    def get_user_by_email(self, email):
        # Scan is inefficient for large tables, but for a prototype it's okay. 
        # In production, we'd use a Global Secondary Index (GSI) on Email.
        response = self.users_table.scan(
            FilterExpression='Email = :e',
            ExpressionAttributeValues={':e': email}
        )
        items = response.get('Items', [])
        return items[0] if items else None

    # Trade Operations
    def execute_trade(self, user_id, symbol, quantity, price, order_type):
        order_id = str(uuid.uuid4())
        timestamp = int(time.time())
        try:
            # 1. Record the order
            self.orders_table.put_item(
                Item={
                    'OrderID': order_id,
                    'UserID': user_id,
                    'StockSymbol': symbol,
                    'Quantity': quantity,
                    'Price': price,
                    'OrderType': order_type,
                    'Timestamp': timestamp
                }
            )
            
            # 2. Update portfolio
            # This is a simplified portfolio update.
            # In production, this should be a transaction.
            res = self.portfolio_table.get_item(
                Key={'UserID': user_id, 'StockSymbol': symbol}
            )
            current_holding = res.get('Item') or {'Quantity': 0}
            
            new_quantity = current_holding.get('Quantity', 0)
            if order_type == 'BUY':
                new_quantity += quantity
            else:
                new_quantity -= quantity
                if new_quantity < 0:
                    return {'success': False, 'error': 'Insufficient holdings'}

            self.portfolio_table.put_item(
                Item={
                    'UserID': user_id,
                    'StockSymbol': symbol,
                    'Quantity': new_quantity,
                    'LastUpdated': timestamp
                }
            )
            return {'success': True}
        except ClientError as e:
            return {'success': False, 'error': str(e)}

    def get_portfolio(self, user_id):
        response = self.portfolio_table.query(
            KeyConditionExpression='UserID = :u',
            ExpressionAttributeValues={':u': user_id}
        )
        return response.get('Items', [])

    def get_transactions(self, user_id):
        # Again, scan is for simplicity in prototype. 
        # Use GSI on UserID for production Orders table.
        response = self.orders_table.scan(
            FilterExpression='UserID = :u',
            ExpressionAttributeValues={':u': user_id}
        )
        return sorted(response.get('Items', []), key=lambda x: x['Timestamp'], reverse=True)

db_client = DynamoClient()
