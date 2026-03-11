"""
Main Flask Application
This is the main file that runs the web server
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import (
    create_tables, get_all_customers, clear_served_customers,
    get_all_counters, free_counter, get_served_statistics
)
from queue_logic import (
    get_queue_status,
    add_new_customer,
    serve_customer,
    change_priority,
    get_queue_statistics,
    get_customer_position,
    search_customer_in_queue,
    get_next_customer
)
import webbrowser
import threading

# Create Flask app
app = Flask(__name__)

# Secret key for session management (needed for admin login)
app.secret_key = 'your-secret-key-here-12345'

# Simple admin credentials (hardcoded for academic project)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'admin123'

# Initialize database when app starts
create_tables()

# ==================== ADMIN ROUTES ====================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """
    Admin login page
    GET: Show login form
    POST: Validate credentials
    """
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check credentials
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    """
    Admin logout
    """
    session.pop('admin_logged_in', None)
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    """
    Admin dashboard - shows queue status and controls
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    # Get queue data
    queue = get_queue_status()
    stats = get_queue_statistics()
    counters = get_all_counters()
    served_stats = get_served_statistics()
    
    return render_template('admin_dashboard.html', 
                         queue=queue, 
                         stats=stats, 
                         counters=counters,
                         served_stats=served_stats)

@app.route('/admin/add_customer', methods=['GET', 'POST'])
def add_customer():
    """
    Add new customer to queue
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        priority = request.form.get('priority')
        
        # Validate input
        if not name or not phone or not priority:
            flash('All fields are required', 'error')
        else:
            # Add customer
            success = add_new_customer(name, phone, priority)
            
            if success:
                flash(f'Customer {name} added successfully!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Error adding customer', 'error')
    
    return render_template('add_customer.html')

@app.route('/admin/serve_next')
def serve_next():
    """
    Serve the next customer in queue
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    served = serve_customer()
    
    if served:
        flash(f'Served: {served["name"]} ({served["priority_type"]})', 'success')
    else:
        flash('Queue is empty', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/change_priority/<int:customer_id>', methods=['POST'])
def change_customer_priority(customer_id):
    """
    Change a customer's priority
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    new_priority = request.form.get('new_priority')
    
    success = change_priority(customer_id, new_priority)
    
    if success:
        flash('Priority updated successfully', 'success')
    else:
        flash('Error updating priority', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/clear_served')
def clear_served():
    """
    Remove all served customers from database
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    success = clear_served_customers()
    
    if success:
        flash('Served customers cleared', 'success')
    else:
        flash('Error clearing customers', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/free_counter/<int:counter_number>')
def admin_free_counter(counter_number):
    """
    Free up a counter (mark as available)
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    success = free_counter(counter_number)
    
    if success:
        flash(f'Counter {counter_number} is now available', 'success')
    else:
        flash('Error freeing counter', 'error')
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/search', methods=['GET', 'POST'])
def search_customer_route():
    """
    Search for a customer in the queue
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    search_results = None
    search_term = None
    
    if request.method == 'POST':
        search_term = request.form.get('search_term')
        
        if search_term:
            search_results = search_customer_in_queue(search_term)
            
            if not search_results:
                flash(f'No customer found with ID/Name: {search_term}', 'error')
        else:
            flash('Please enter a search term', 'error')
    
    # Get current queue and stats for display
    queue = get_queue_status()
    stats = get_queue_statistics()
    counters = get_all_counters()
    served_stats = get_served_statistics()
    
    return render_template('search_customer.html', 
                         search_results=search_results,
                         search_term=search_term,
                         queue=queue,
                         stats=stats,
                         counters=counters,
                         served_stats=served_stats)

@app.route('/admin/statistics')
def view_statistics():
    """
    View detailed statistics page
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    served_stats = get_served_statistics()
    queue_stats = get_queue_statistics()
    counters = get_all_counters()
    
    return render_template('statistics.html',
                         served_stats=served_stats,
                         queue_stats=queue_stats,
                         counters=counters)

@app.route('/admin/all_customers')
def view_all_customers():
    """
    View all customers (for debugging/admin purposes)
    """
    # Check if admin is logged in
    if not session.get('admin_logged_in'):
        flash('Please login first', 'error')
        return redirect(url_for('admin_login'))
    
    all_customers = get_all_customers()
    
    return render_template('all_customers.html',
                         customers=all_customers)

# ==================== CUSTOMER ROUTES ====================

@app.route('/')
@app.route('/customer')
def customer_view():
    """
    Customer view - shows current queue
    """
    queue = get_queue_status()
    stats = get_queue_statistics()
    next_customer = get_next_customer()
    counters = get_all_counters()
    
    # Filter only busy counters for customer view
    busy_counters = [c for c in counters if c['status'] == 'busy']
    
    return render_template('customer_view.html', 
                         queue=queue, 
                         stats=stats,
                         next_customer=next_customer,
                         busy_counters=busy_counters)

# ==================== HOME ROUTE ====================

@app.route('/home')
def home():
    """
    Home page with options
    """
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Bank Queue System</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                text-align: center;
                padding: 50px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .container {
                background: white;
                color: #333;
                padding: 40px;
                border-radius: 10px;
                max-width: 500px;
                margin: 0 auto;
                box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            }
            h1 { color: #667eea; }
            a {
                display: inline-block;
                margin: 10px;
                padding: 15px 30px;
                background: #667eea;
                color: white;
                text-decoration: none;
                border-radius: 5px;
                font-size: 18px;
            }
            a:hover { background: #764ba2; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏦 Smart Bank Queue System</h1>
            <p>Welcome! Please choose an option:</p>
            <a href="/customer">👥 Customer View</a>
            <a href="/admin/login">🔐 Admin Login</a>
        </div>
    </body>
    </html>
    '''

# Run the Flask app
if __name__ == '__main__':
    print("\n" + "="*50)
    print("🏦 Smart Bank Queue Management System")
    print("="*50)
    print("Server starting...")
    print("Visit: http://127.0.0.1:5000/home")
    print("Admin Login: username='admin', password='admin123'")
    print("="*50 + "\n")
    
    # Function to open browser automatically
    def open_browser():
        webbrowser.open('http://127.0.0.1:5000/home')
    
    # Open browser in a separate thread after a short delay
    timer = threading.Timer(1.5, open_browser)
    timer.start()
    
    app.run(debug=True, port=5000, use_reloader=False)
