from dotenv import load_dotenv
from pathlib import Path

env_path = Path(r"C:\Users\Jatin Rajput\OneDrive\Desktop\smart_inventory2\.env")
load_dotenv(dotenv_path=env_path)

from flask import Flask
import os
from flask_mysqldb import MySQL

# Fetch credentials from environment variables
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD')  # No default; must be set in environment
MYSQL_DB = os.getenv('MYSQL_DB', 'inventorydb')

app.config['MYSQL_HOST'] = MYSQL_HOST
app.config['MYSQL_USER'] = MYSQL_USER
app.config['MYSQL_PASSWORD'] = MYSQL_PASSWORD
app.config['MYSQL_DB'] = MYSQL_DB

mysql = MySQL(app)


