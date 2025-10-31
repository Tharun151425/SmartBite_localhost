import sqlite3
from datetime import datetime
import json
import os

class Database:
    def __init__(self, db_name="smartbite.db"):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Calories table with servings column
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS calories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                food_name TEXT UNIQUE NOT NULL,
                grams REAL NOT NULL,
                servings REAL NOT NULL DEFAULT 0
            )
        """)
        
        # Check if servings column exists, if not add it
        cursor.execute("PRAGMA table_info(calories)")
        columns = [col[1] for col in cursor.fetchall()]
        if 'servings' not in columns:
            cursor.execute("ALTER TABLE calories ADD COLUMN servings REAL NOT NULL DEFAULT 0")
        
        # Daily table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                cal_consumed REAL DEFAULT 0,
                cal_burnt REAL DEFAULT 0,
                steps INTEGER DEFAULT 0,
                distance REAL DEFAULT 0
            )
        """)
        
        # Meals table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS meals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                meal_cal REAL NOT NULL,
                foods_detected TEXT NOT NULL
            )
        """)
        
        # Fitbit token table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS fitbit_token (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                access_token TEXT NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
        
        # Insert calorie data
        self.insert_calorie_data()
    
    def insert_calorie_data(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Food data: (name, calories_per_100g, calories_per_serving)
        foods = [
            ("Banana", 105/100, 105),
            ("Burger", 340/100, 340),
            ("Chapati", 64/100, 64),
            ("Chutney", 25/100, 25),
            ("Dhokla", 60/100, 60),
            ("Dosa", 106/100, 106),
            ("French_Fries", 137/100, 137),
            ("Gulab_Jamun", 145/100, 145),
            ("Idli", 40/100, 40),
            ("Jalebi", 150/100, 150),
            ("Kaju_Katli", 50/100, 50),
            ("Kesari_Bath", 256/100, 256),
            ("Momos", 70/100, 70),
            ("Mysore_Pak", 170/100, 170),
            ("Noodles", 219/100, 219),
            ("Omelette", 93/100, 93),
            ("Paani_Puri", 25/100, 25),
            ("Palak_Paneer", 169/100, 169),
            ("Paneer_Curry", 211/100, 211),
            ("Pizza", 667/100, 667),
            ("Pizza_Slice", 188/100, 188),
            ("Poha", 270/100, 270),
            ("Pongal", 153/100, 153),
            ("Poori", 107/100, 107),
            ("Puri", 107/100, 107),
            ("Red_Apple", 72/100, 72),
            ("Sabudana_Vada", 99/100, 99),
            ("Sambar", 273/100, 273),
            ("Samosa", 308/100, 308),
            ("Vada", 185/100, 185),
            ("White_Rice", 129/100, 129)
        ]
        
        for food in foods:
            cursor.execute("""
                INSERT OR REPLACE INTO calories (food_name, grams, servings) 
                VALUES (?, ?, ?)
            """, food)
        
        conn.commit()
        conn.close()

# Database helper functions
def todays_date():
    return datetime.today().strftime("%Y-%m-%d")

def timestampz():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def get_cal_consumed(db, today_date):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT cal_consumed FROM daily WHERE date = ?", (today_date,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 0

def ensure_daily_entry(db, today_date):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM daily WHERE date = ?", (today_date,))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO daily (date, cal_consumed, cal_burnt, steps, distance) VALUES (?, 0, 0, 0, 0)",
            (today_date,)
        )
        conn.commit()
    conn.close()

def new_meal_insert(db, today_date, meal_cal, foods_detected):
    ensure_daily_entry(db, today_date)
    conn = db.get_connection()
    cursor = conn.cursor()
    
    cursor.execute(
        "INSERT INTO meals (date, timestamp, meal_cal, foods_detected) VALUES (?, ?, ?, ?)",
        (today_date, timestampz(), meal_cal, json.dumps(foods_detected))
    )
    
    # Update daily calories
    cursor.execute(
        "UPDATE daily SET cal_consumed = cal_consumed + ? WHERE date = ?",
        (meal_cal, today_date)
    )
    
    conn.commit()
    conn.close()

def get_latest_daily_data(db, today_date):
    ensure_daily_entry(db, today_date)
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM daily WHERE date = ?", (today_date,))
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            "cal_consumed": result[2],
            "cal_burnt": result[3],
            "steps": result[4],
            "distance": result[5]
        }
    return {"cal_consumed": 0, "cal_burnt": 0, "steps": 0, "distance": 0}

def get_meal_history(db, days=1):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT timestamp, meal_cal, foods_detected FROM meals ORDER BY timestamp DESC LIMIT ?",
        (days * 20,)
    )
    results = cursor.fetchall()
    conn.close()
    
    return [
        {
            "timestamp": r[0],
            "meal_cal": r[1],
            "foods_detected": json.loads(r[2])
        }
        for r in results
    ]

def get_calories_for_food(db, food_name):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT grams FROM calories WHERE food_name = ?", (food_name,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 1.0

def get_calories_per_serving(db, food_name):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT servings FROM calories WHERE food_name = ?", (food_name,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else 100

def save_fitbit_token(db, token):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM fitbit_token")
    cursor.execute("INSERT INTO fitbit_token (access_token) VALUES (?)", (token,))
    conn.commit()
    conn.close()

def get_fitbit_token(db):
    conn = db.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT access_token FROM fitbit_token ORDER BY id DESC LIMIT 1")
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None