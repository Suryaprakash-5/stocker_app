import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-dev-key-change-me')
    AWS_REGION = os.environ.get('AWS_REGION', 'us-east-1')
    
    # DynamoDB Table Names
    USERS_TABLE = os.environ.get('USERS_TABLE', 'StockerUsers')
    ORDERS_TABLE = os.environ.get('ORDERS_TABLE', 'StockerOrders')
    PORTFOLIO_TABLE = os.environ.get('PORTFOLIO_TABLE', 'StockerPortfolio')
    
    # Session config
    SESSION_TYPE = 'filesystem'
