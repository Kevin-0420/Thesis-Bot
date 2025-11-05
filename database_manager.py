import sqlite3
import os

# This will be the name of our database file
DB_FILE = "lcba_campus.db"

def initialize_database():
    """
    Creates the database and tables if they don't already exist.
    """
    print("[DB Log] Initializing database...")
    
    # connect() will create the file if it doesn't exist
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # --- 1. Create Users Table ---
    # This will store info for RFID authentication later
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        rfid_uid TEXT UNIQUE
    );
    """)
    
    # --- 2. Create School Info Table ---
    # A simple Key-Value table to store all the school's facts.
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS school_info (
        info_key TEXT PRIMARY KEY,
        info_value TEXT NOT NULL,
        category TEXT
    );
    """)
    
    # --- 3. Create Logs Table ---
    # This will log all queries for analytics
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS query_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        user_id INTEGER,
        query_text TEXT,
        response_text TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    );
    """)
    
    print("[DB Log] Tables created/verified successfully.")
    
    # --- 4. (Optional) Insert Sample Data ---
    # We'll add some facts. We use "OR IGNORE" so it doesn't
    # crash if we run this script again and the data is already there.
    
    # (You can change these values to your real school's info!)
    sample_data = [
        ('mission', 'LCBA commits itself to the total human development of the learners through value-laden and competency-based education, policy-relevant research, and sustainable community involvement.', 'about'),
        ('vision', 'LCBA envisions to become an autonomous higher education institution committed to producing holistically developed and globally competitive lifelong learners.', 'about'),
        ('quality_objectives', 'To achieve academic excellence and foster innovation.', 'about'),
        ('registrar_location', 'The Registrar''s Office is in the Admin Building, Room 101. Please take a few steps to the right, then you''ll see the hallway before reaching the grounds, take a left turn and walk straight until you can see the vendin machine, then lastly, turn right and you should be able to see the Registrar''office', 'location'),
        ('registrar_hours', '8:00 AM to 5:00 PM, Monday to Friday.', 'hours'),
        ('library_hours', '8:00 AM to 5:00 PM, Monday to Friday.', 'hours'),
        ('core_values', 'The LCBA''s 4 core values are INTEGRITY, This means doing the right thing even when no one is looking, POSITIVITY, This is finding the good in everything, MINDFULNESS, This is means respecting and accepting individual differences, and EXCELLENCE, This is exemplofying proper attitude, skill, and knowledge.', 'about'),
        ('philosophy', 'Inspired by Dr. Jose Rizal''s educational principles, LCBA Education upholds a balanced curriculum towards holistic development for a better quality of life.', 'about'),
        ('LCBA_founder', 'The founder of LCBA is DON PEDRO EEL. YAMAS', 'about')
    ]
    
    try:
        cursor.executemany("INSERT OR IGNORE INTO school_info (info_key, info_value, category) VALUES (?, ?, ?)",
                           sample_data)
        print("[DB Log] Sample data inserted/verified.")
    except Exception as e:
        print(f"[DB Log] Error inserting sample data: {e}")
        
    conn.commit()  # Save all the changes
    conn.close()   # Close the connection

def fetch_school_info(key):
    """
    Fetches a specific piece of info from the database.
    """
    if not os.path.exists(DB_FILE):
        initialize_database()  # Create DB if it got deleted
        
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # The (key,) is a tuple, which is how sqlite3 safely accepts variables
    cursor.execute("SELECT info_value FROM school_info WHERE info_key = ?", (key,))
    
    # fetchone() gets the first result
    result = cursor.fetchone()
    
    conn.close()
    
    if result:
        return result[0]  # Return just the text value (e.g., "The mission is...")
    else:
        return None  # Return None if the key wasn't found

# --- 5. Let's Test It! ---
# This part only runs when you execute this file directly
if __name__ == "__main__":
    print("--- Testing Database (Phase 2) ---")
    
    # This will create the .db file and all the tables
    initialize_database()
    
    print("\n--- Fetching Data ---")
    
    # Test 1: Get the mission
    mission = fetch_school_info('mission')
    print(f"Mission: {mission}")
    
    # Test 2: Get the registrar's hours
    hours = fetch_school_info('registrar_hours')
    print(f"Registrar Hours: {hours}")
    
    # Test 3: Get a fake key
    fake = fetch_school_info('nonexistent_key')
    print(f"Fake Info: {fake}")