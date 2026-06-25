# config.py
import os

class Config:
    SECRET_KEY = 'inventory_secret_key_2024'
    
    # ── Change these to match your MySQL setup ──
    MYSQL_HOST     = 'localhost'
    MYSQL_USER     = 'root'
    MYSQL_PASSWORD = 'Dev@9906'   # your MySQL root password
    MYSQL_DATABASE = 'inventory_db'
    MYSQL_PORT     = 3306