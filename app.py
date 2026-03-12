import logging
from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import Config
from aws.dynamo_client import db_client
from werkzeug.security import check_password_hash
import functools

# Configure Logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')

app = Flask(__name__)
app.config.from_object(Config)

# Auth Decorator
def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(**kwargs)
    return wrapped_view

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        result = db_client.register_user(username, email, password)
        if result['success']:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash(f"Error: {result['error']}", 'danger')
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = db_client.get_user_by_email(email)
        if user and check_password_hash(user['PasswordHash'], password):
            session['user_id'] = user['UserID']
            session['username'] = user['Username']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'danger')
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    import random
    # Mock stock data with slight random fluctuation
    stocks = [
        {'symbol': 'AAPL', 'name': 'Apple Inc.', 'price': 150.25 + random.uniform(-0.5, 0.5)},
        {'symbol': 'GOOGL', 'name': 'Alphabet Inc.', 'price': 2800.50 + random.uniform(-1.0, 1.0)},
        {'symbol': 'MSFT', 'name': 'Microsoft Corp.', 'price': 310.10 + random.uniform(-0.3, 0.3)},
        {'symbol': 'TSLA', 'name': 'Tesla Inc.', 'price': 700.80 + random.uniform(-2.0, 2.0)},
        {'symbol': 'AMZN', 'name': 'Amazon.com Inc.', 'price': 3300.20 + random.uniform(-1.5, 1.5)}
    ]
    return render_template('dashboard.html', stocks=stocks)

@app.route('/portfolio')
@login_required
def portfolio():
    holdings = db_client.get_portfolio(session['user_id'])
    # In a real app, we'd fetch current prices and calculate totals
    return render_template('portfolio.html', holdings=holdings)

@app.route('/trade', methods=['GET', 'POST'])
@login_required
def trade():
    if request.method == 'POST':
        symbol = request.form['symbol']
        quantity = int(request.form['quantity'])
        price = float(request.form['price'])
        order_type = request.form['order_type'] # BUY or SELL
        
        result = db_client.execute_trade(session['user_id'], symbol, quantity, price, order_type)
        if result['success']:
            flash(f'Trade executed: {order_type} {quantity} {symbol}', 'success')
            return redirect(url_for('portfolio'))
        else:
            flash(f"Error: {result['error']}", 'danger')
            
    symbol = request.args.get('symbol', 'AAPL')
    price = request.args.get('price', 150.25)
    return render_template('trades.html', symbol=symbol, price=price)

@app.errorhandler(Exception)
def handle_exception(e):
    # Log the error and the request that caused it
    app.logger.error(f"Request: {request.url} | Error: {str(e)}", exc_info=True)
    return f"Internal Server Error: {str(e)}", 500

@app.route('/history')
@login_required
def history():
    transactions = db_client.get_transactions(session['user_id'])
    return render_template('history.html', transactions=transactions)

if __name__ == '__main__':
    app.run(debug=True)
