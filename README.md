# Stocker – Cloud-Native Stock Trading Platform

Stocker is a modern, high-performance stock trading simulation platform built with Python (Flask) and AWS (DynamoDB).

## ✨ Features
- **Secure Auth**: Register and Login with session persistence.
- **Premium UI**: Sleek, dark-mode design with glassmorphism effects.
- **Real-Time Trading**: Execute Buy/Sell orders instantly.
- **Portfolio Tracking**: Monitor your holdings and total investment in real-time.
- **Transaction History**: Comprehensive log of all your trades.

## 🚀 Getting Started

### Local Setup
1. **Clone & Install**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Run Locally**:
   ```bash
   python app.py
   ```
   *Note: If AWS credentials are not found, the app will automatically fall back to a local in-memory mock for DynamoDB.*

### AWS Deployment
1. Launch an EC2 instance (Ubuntu).
2. Install Python, Nginx, and Gunicorn.
3. Use `aws/dynamodb_setup.py` to create the DynamoDB tables.
4. Set up Nginx as a reverse proxy for the Flask app.

## 🛠️ Technology Stack
- **Backend**: Flask
- **Frontend**: HTML, CSS (Vanilla + Premium Design), JS
- **Database**: Amazon DynamoDB
- **SDK**: Boto3
- **Server**: Gunicorn + Nginx
