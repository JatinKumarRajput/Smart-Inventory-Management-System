from dotenv import load_dotenv
from pathlib import Path

env_path = Path(r"C:\Users\Jatin Rajput\OneDrive\Desktop\smart_inventory2\.env")
load_dotenv(dotenv_path=env_path)

import os
from flask import Flask, request, jsonify
from flask_mysqldb import MySQL
from flask_cors import CORS  
from flask import session, abort
from functools import wraps
import bcrypt

app = Flask(__name__)


app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD')  
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'inventorydb')
app.secret_key = os.getenv('SECRET_KEY', 'supersecretkey')  

mysql = MySQL(app)
CORS(app, origins=["http://127.0.0.1:3000"])  

def role_required(roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if 'role' not in session or session['role'] not in roles:
                abort(403)  # Forbidden
            return f(*args, **kwargs)
        return wrapper
    return decorator

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data['username']
    password = data['password']

    cursor = mysql.connection.cursor()
    cursor.execute("SELECT user_id, password, role FROM Users WHERE username=%s", (username,))
    user = cursor.fetchone()
    cursor.close()

    if user:
        stored_password = user[1]
        if username in ['admin', 'staff1', 'staff2']:
            if password == stored_password:
                session['user_id'] = user[0]
                session['username'] = username
                session['role'] = user[2]
                return jsonify({"message": "Login successful", "role": user[2]}), 200
        else:
            if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
                session['user_id'] = user[0]
                session['username'] = username
                session['role'] = user[2]
                return jsonify({"message": "Login successful", "role": user[2]}), 200

    return jsonify({"message": "Invalid username or password"}), 401


@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"message": "Logged out"}), 200

from flask import send_from_directory

FRONTEND_PATH = r'C:\Users\Jatin Rajput\OneDrive\Desktop\smart_inventory2\frontend'

@app.route('/')
def index():
    return send_from_directory(FRONTEND_PATH, 'index.html')

@app.route('/<path:path>')
def static_proxy(path):
    return send_from_directory(FRONTEND_PATH, path)


# ----------------------------------------
# Products Endpoints
# ----------------------------------------
@app.route('/api/products', methods=['GET'])
def get_products():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT product_id, product_name, price, category FROM Products")
    products = cursor.fetchall()
    cursor.close()
    result = [{"product_id": row[0], "product_name": row[1], "price": float(row[2]), "category": row[3]} for row in products]
    return jsonify(result)

@app.route('/api/products', methods=['POST'])
@role_required(['admin'])
def add_product():
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Products (product_name, price, category) VALUES (%s, %s, %s)",
                   (data['product_name'], data['price'], data['category']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Product added!"}), 201

@app.route('/api/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE Products SET product_name=%s, price=%s, category=%s WHERE product_id=%s",
                   (data['product_name'], data['price'], data['category'], product_id))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Product updated!"})

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Products WHERE product_id=%s", (product_id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Product deleted!"})

# ----------------------------------------
# Suppliers Endpoints
# ----------------------------------------
@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT supplier_id, supplier_name, contact_email, phone FROM Suppliers")
    suppliers = cursor.fetchall()
    cursor.close()
    result = [{"supplier_id": row[0], "supplier_name": row[1], "contact_email": row[2], "phone": row[3]} for row in suppliers]
    return jsonify(result)

@app.route('/api/suppliers', methods=['POST'])
def add_supplier():
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Suppliers (supplier_name, contact_email, phone) VALUES (%s, %s, %s)",
                   (data['supplier_name'], data['contact_email'], data['phone']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Supplier added!"}), 201

@app.route('/api/suppliers/<int:supplier_id>', methods=['PUT'])
def update_supplier(supplier_id):
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE Suppliers SET supplier_name=%s, contact_email=%s, phone=%s WHERE supplier_id=%s",
                   (data['supplier_name'], data['contact_email'], data['phone'], supplier_id))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Supplier updated!"})

@app.route('/api/suppliers/<int:supplier_id>', methods=['DELETE'])
def delete_supplier(supplier_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Suppliers WHERE supplier_id=%s", (supplier_id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Supplier deleted!"})

# ----------------------------------------
# Inventory Endpoints
# ----------------------------------------
@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT Inventory.inventory_id, Products.product_name, Inventory.quantity, Suppliers.supplier_name, Inventory.last_updated
        FROM Inventory
        JOIN Products ON Inventory.product_id=Products.product_id
        JOIN Suppliers ON Inventory.supplier_id=Suppliers.supplier_id
        ORDER BY Inventory.last_updated DESC
    """)
    inventory = cursor.fetchall()
    cursor.close()
    result = [{"inventory_id": row[0], "product_name": row[1], "quantity": row[2], "supplier_name": row[3], "last_updated": str(row[4])} for row in inventory]
    return jsonify(result)


@app.route('/api/inventory', methods=['POST'])
def add_inventory():
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Inventory (product_id, quantity, supplier_id, last_updated) VALUES (%s, %s, %s, NOW())",
                   (data['product_id'], data['quantity'], data['supplier_id']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Inventory record added!"}), 201

@app.route('/api/inventory/<int:inventory_id>', methods=['PUT'])
def update_inventory(inventory_id):
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE Inventory SET product_id=%s, quantity=%s, supplier_id=%s, last_updated=NOW() WHERE inventory_id=%s",
                   (data['product_id'], data['quantity'], data['supplier_id'], inventory_id))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Inventory updated!"})

@app.route('/api/inventory/<int:inventory_id>', methods=['DELETE'])
def delete_inventory(inventory_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Inventory WHERE inventory_id=%s", (inventory_id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Inventory record deleted!"})

# ----------------------------------------
# Transactions Endpoints
# ----------------------------------------
@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT Transactions.transaction_id, Products.product_name, Transactions.type, Transactions.date, Transactions.quantity
        FROM Transactions
        JOIN Products ON Transactions.product_id=Products.product_id
        ORDER BY Transactions.date DESC
    """)
    transactions = cursor.fetchall()
    cursor.close()
    result = [{"transaction_id": row[0], "product_name": row[1], "type": row[2], "date": str(row[3]), "quantity": row[4]} for row in transactions]
    return jsonify(result)


@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Transactions (product_id, type, date, quantity) VALUES (%s, %s, NOW(), %s)",
                   (data['product_id'], data['type'], data['quantity']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Transaction added!"}), 201

@app.route('/api/transactions/<int:transaction_id>', methods=['PUT'])
def update_transaction(transaction_id):
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE Transactions SET product_id=%s, type=%s, date=NOW(), quantity=%s WHERE transaction_id=%s",
                   (data['product_id'], data['type'], data['quantity'], transaction_id))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Transaction updated!"})

@app.route('/api/transactions/<int:transaction_id>', methods=['DELETE'])
def delete_transaction(transaction_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Transactions WHERE transaction_id=%s", (transaction_id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Transaction deleted!"})

# ----------------------------------------
# Alerts Endpoints
# ----------------------------------------
@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    cursor = mysql.connection.cursor()
    cursor.execute("""
        SELECT Alerts.alert_id, Products.product_name, Alerts.type, Alerts.message, Alerts.created_date
        FROM Alerts
        JOIN Products ON Alerts.product_id=Products.product_id
    """)
    alerts = cursor.fetchall()
    cursor.close()
    result = [{"alert_id": row[0], "product_name": row[1], "type": row[2], "message": row[3], "created_date": str(row[4])} for row in alerts]
    return jsonify(result)

@app.route('/api/alerts', methods=['POST'])
def add_alert():
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Alerts (product_id, type, message, created_date) VALUES (%s, %s, %s, NOW())",
                   (data['product_id'], data['type'], data['message']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Alert added!"}), 201

@app.route('/api/alerts/<int:alert_id>', methods=['PUT'])
def update_alert(alert_id):
    data = request.json
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE Alerts SET product_id=%s, type=%s, message=%s, created_date=NOW() WHERE alert_id=%s",
                   (data['product_id'], data['type'], data['message'], alert_id))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Alert updated!"})

@app.route('/api/alerts/<int:alert_id>', methods=['DELETE'])
def delete_alert(alert_id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM Alerts WHERE alert_id=%s", (alert_id,))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "Alert deleted!"})

# ----------------------------------------
# User Endpoints (for registration and list, add login logic similarly)
# ----------------------------------------
@app.route('/api/users', methods=['GET'])
def get_users():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT user_id, username, role FROM Users")
    users = cursor.fetchall()
    cursor.close()
    result = [{"user_id": row[0], "username": row[1], "role": row[2]} for row in users]
    return jsonify(result)

@app.route('/api/users', methods=['POST'])
def add_user():
    data = request.json
    hashed = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
    cursor = mysql.connection.cursor()
    cursor.execute("INSERT INTO Users (username, password, role) VALUES (%s, %s, %s)",
                   (data['username'], hashed.decode('utf-8'), data['role']))
    mysql.connection.commit()
    cursor.close()
    return jsonify({"message": "User added!"}), 201

if __name__ == "__main__":
    app.run(debug=True)

