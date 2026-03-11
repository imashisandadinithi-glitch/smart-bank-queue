"""
Database Connection and Query Functions
This file handles all database operations
"""

import sqlite3
from datetime import datetime

# Database file name
DATABASE = 'bank_queue.db'

def get_db_connection():
    """
    Create and return a database connection
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # This allows us to access columns by name
    return conn

def create_tables():
    """
    Create the customers table and counters table if they don't exist
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create customers table with counter assignment
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            priority_type TEXT NOT NULL,
            priority_value INTEGER NOT NULL,
            status TEXT DEFAULT 'waiting',
            counter_number INTEGER,
            served_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create counters table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS counters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            counter_number INTEGER UNIQUE NOT NULL,
            status TEXT DEFAULT 'available',
            current_customer_id INTEGER,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Initialize 5 service counters if they don't exist
    cursor.execute('SELECT COUNT(*) FROM counters')
    count = cursor.fetchone()[0]
    
    if count == 0:
        for i in range(1, 6):  # Create 5 counters
            cursor.execute('''
                INSERT INTO counters (counter_number, status)
                VALUES (?, 'available')
            ''', (i,))
    
    conn.commit()
    conn.close()
    print("Database tables created successfully!")
    print("5 Service counters initialized!")

def add_customer_to_db(name, phone, priority_type):
    """
    Add a new customer to the database
    
    Args:
        name: Customer name
        phone: Phone number
        priority_type: "Normal", "VIP", or "Emergency"
    
    Returns:
        True if successful, False otherwise
    """
    # Convert priority type to value
    priority_map = {
        "Normal": 1,
        "VIP": 2,
        "Emergency": 3
    }
    
    priority_value = priority_map.get(priority_type, 1)
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO customers (name, phone, priority_type, priority_value, status)
            VALUES (?, ?, ?, ?, 'waiting')
        ''', (name, phone, priority_type, priority_value))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error adding customer: {e}")
        return False

def get_all_waiting_customers():
    """
    Get all customers who are still waiting
    Ordered by priority (Emergency > VIP > Normal) and then by arrival time (FIFO)
    
    Returns:
        List of customer records
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # SQL query: Order by priority_value (DESC) first, then by created_at (ASC) for FIFO
    cursor.execute('''
        SELECT * FROM customers 
        WHERE status = 'waiting'
        ORDER BY priority_value DESC, created_at ASC
    ''')
    
    customers = cursor.fetchall()
    conn.close()
    return customers

def get_customer_by_id(customer_id):
    """
    Get a specific customer by ID
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM customers WHERE id = ?', (customer_id,))
    customer = cursor.fetchone()
    
    conn.close()
    return customer

def serve_next_customer():
    """
    Mark the highest priority waiting customer as served and assign to counter
    
    Returns:
        The customer who was served, or None if queue is empty
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get the next customer (highest priority, earliest arrival)
    cursor.execute('''
        SELECT * FROM customers 
        WHERE status = 'waiting'
        ORDER BY priority_value DESC, created_at ASC
        LIMIT 1
    ''')
    
    next_customer = cursor.fetchone()
    
    if next_customer:
        # Find an available counter
        cursor.execute('''
            SELECT counter_number FROM counters
            WHERE status = 'available'
            LIMIT 1
        ''')
        
        available_counter = cursor.fetchone()
        
        if available_counter:
            counter_num = available_counter['counter_number']
            
            # Mark customer as served and assign counter
            cursor.execute('''
                UPDATE customers 
                SET status = 'served', 
                    counter_number = ?,
                    served_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (counter_num, next_customer['id']))
            
            # Mark counter as busy
            cursor.execute('''
                UPDATE counters
                SET status = 'busy',
                    current_customer_id = ?,
                    last_updated = CURRENT_TIMESTAMP
                WHERE counter_number = ?
            ''', (next_customer['id'], counter_num))
            
            conn.commit()
        else:
            # No counter available, just mark as served
            cursor.execute('''
                UPDATE customers 
                SET status = 'served',
                    served_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (next_customer['id'],))
            
            conn.commit()
    
    conn.close()
    return next_customer

def update_customer_priority(customer_id, new_priority_type):
    """
    Update a customer's priority
    
    Args:
        customer_id: ID of the customer
        new_priority_type: "Normal", "VIP", or "Emergency"
    """
    priority_map = {
        "Normal": 1,
        "VIP": 2,
        "Emergency": 3
    }
    
    new_priority_value = priority_map.get(new_priority_type, 1)
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE customers 
            SET priority_type = ?, priority_value = ?
            WHERE id = ?
        ''', (new_priority_type, new_priority_value, customer_id))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error updating priority: {e}")
        return False

def get_all_customers():
    """
    Get all customers (both waiting and served)
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM customers 
        ORDER BY created_at DESC
    ''')
    
    customers = cursor.fetchall()
    conn.close()
    return customers

def clear_served_customers():
    """
    Delete all customers who have been served
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM customers WHERE status = "served"')
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error clearing served customers: {e}")
        return False

def get_all_counters():
    """
    Get all service counters with their status
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT c.counter_number, c.status, c.current_customer_id,
               cu.name as customer_name, cu.priority_type
        FROM counters c
        LEFT JOIN customers cu ON c.current_customer_id = cu.id
        ORDER BY c.counter_number ASC
    ''')
    
    counters = cursor.fetchall()
    conn.close()
    return counters

def free_counter(counter_number):
    """
    Mark a counter as available (when customer service is complete)
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE counters
            SET status = 'available',
                current_customer_id = NULL,
                last_updated = CURRENT_TIMESTAMP
            WHERE counter_number = ?
        ''', (counter_number,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error freeing counter: {e}")
        return False

def get_served_statistics():
    """
    Get statistics of served customers by priority type
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT priority_type, COUNT(*) as count
        FROM customers
        WHERE status = 'served'
        GROUP BY priority_type
    ''')
    
    stats = cursor.fetchall()
    
    # Convert to dictionary
    stats_dict = {
        'Normal': 0,
        'VIP': 0,
        'Emergency': 0,
        'Total': 0
    }
    
    for row in stats:
        stats_dict[row['priority_type']] = row['count']
        stats_dict['Total'] += row['count']
    
    conn.close()
    return stats_dict

def search_customer(search_term):
    """
    Search for a customer by ID or Name (both waiting and served)
    
    Args:
        search_term: Customer ID or Name to search
    
    Returns:
        List of matching customers
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Try to search by ID first (if search_term is numeric)
    try:
        customer_id = int(search_term)
        cursor.execute('''
            SELECT * FROM customers
            WHERE id = ?
            ORDER BY created_at DESC
        ''', (customer_id,))
    except ValueError:
        # Search by name (case-insensitive, partial match)
        cursor.execute('''
            SELECT * FROM customers
            WHERE LOWER(name) LIKE ?
            ORDER BY created_at DESC
        ''', (f'%{search_term.lower()}%',))
    
    results = cursor.fetchall()
    conn.close()
    return results
