# Smart Bank Queue Management System

An academic project demonstrating a simple queue management system with priority handling.

## 🎯 Project Overview

This is a web-based queue management system built with Python Flask for academic purposes. It implements a priority queue system for bank customers with three priority levels: Normal, VIP, and Emergency.

## 📋 Features

### Admin Features
- Admin login (username: admin, password: admin123)
- Add customers to queue
- Assign/change customer priority
- View full queue with statistics
- Serve next customer (based on priority)
- **🆕 Automatic Counter Assignment** - Customers are automatically assigned to available service counters
- **🆕 Quick Customer Search** - Search for customers by ID or Name and see their position
- **🆕 Service Counter Management** - View and manage 5 service counters (mark as available/busy)
- **🆕 Detailed Statistics** - Track how many Normal, VIP, and Emergency customers were served
- Clear served customers

### Customer Features
- View current queue status
- **🆕 See "NOW SERVING" banner** - Prominently displays the next customer to be called
- **🆕 View customers currently being served** - Shows which customers are at which counters
- **🆕 Auto-refresh every 10 seconds** - Page automatically updates to show latest status
- See queue position
- View priority types
- Real-time statistics

### New Features Highlights

#### 1. Service Counter Assignment
- System has 5 service counters
- When "Serve Next" is clicked, customer is automatically assigned to an available counter
- Counters show current status (Available/Busy)
- Displays which customer is being served at each counter
- Admin can manually free up counters when service is complete

#### 2. Customer Search
- Search by Customer ID (number) or Name (text)
- Shows exact position in queue
- Displays customer priority and waiting time
- Quick access to customer information

#### 3. Served Customer Statistics
- Total customers served
- Breakdown by priority type (Normal, VIP, Emergency)
- Percentage distribution
- Counter utilization statistics

#### 4. NOW SERVING Display (Customer View)
- Large, prominent banner showing the next customer to be called
- Animated display with blinking notification bell
- Shows customer name and priority level
- Displays customers currently being served at each counter
- Auto-refreshes every 10 seconds to stay updated
- Empty state when no customers are waiting

## 🛠️ Technology Stack

- **Backend:** Python 3.x
- **Web Framework:** Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Development Tool:** VS Code

## 📁 Project Structure

```
smart-bank-queue/
│
├── app.py                  # Main Flask application
├── queue_logic.py          # Queue management logic
├── database.py             # Database operations
├── init_db.py              # Database initialization
│
├── templates/              # HTML templates
│   ├── admin_login.html
│   ├── admin_dashboard.html
│   ├── customer_view.html
│   └── add_customer.html
│
├── static/                 # CSS and JavaScript
│   ├── style.css
│   └── script.js
│
└── bank_queue.db          # SQLite database (auto-created)
```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Visual Studio Code (recommended)

### Method 1: Quick Start (Easiest - Auto Browser Open!)

**For Windows:**
1. Extract the ZIP file
2. Double-click `START_PROJECT.bat`
3. Browser will open automatically!

**For Mac/Linux:**
1. Extract the ZIP file
2. Open Terminal in the project folder
3. Run: `./START_PROJECT.sh`
4. Browser will open automatically!

### Method 2: Manual Start

### Step 1: Install Flask
```bash
pip install flask
```

### Step 2: Initialize Database
```bash
python init_db.py
```

### Step 3: Run the Application
```bash
python app.py
```

**Note:** Browser will automatically open to `http://127.0.0.1:5000/home`

### Step 4: Access the Application (if browser doesn't open)
Manually visit:
- Home Page: `http://127.0.0.1:5000/home`
- Customer View: `http://127.0.0.1:5000/customer`
- Admin Login: `http://127.0.0.1:5000/admin/login`

## 🔐 Admin Credentials

- **Username:** admin
- **Password:** admin123

## 📊 How the Queue Works

### Priority Levels
1. **Emergency** (Priority 3) - Highest priority
2. **VIP** (Priority 2) - Medium priority
3. **Normal** (Priority 1) - Lowest priority

### Queue Logic
- Customers are served based on priority: Emergency → VIP → Normal
- Within the same priority level, FIFO (First In, First Out) is maintained
- The system uses SQL ORDER BY with two criteria:
  1. `priority_value DESC` - Highest priority first
  2. `created_at ASC` - Earliest arrival first

### Example
If queue contains:
- Customer A: Normal (10:00)
- Customer B: VIP (10:01)
- Customer C: Normal (10:02)
- Customer D: Emergency (10:03)

Serving order will be:
1. Customer D (Emergency)
2. Customer B (VIP)
3. Customer A (Normal - arrived first)
4. Customer C (Normal)

## 🗄️ Database Schema

### customers table
```sql
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    priority_type TEXT NOT NULL,
    priority_value INTEGER NOT NULL,
    status TEXT DEFAULT 'waiting',
    counter_number INTEGER,
    served_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### counters table (NEW!)
```sql
CREATE TABLE counters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    counter_number INTEGER UNIQUE NOT NULL,
    status TEXT DEFAULT 'available',
    current_customer_id INTEGER,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 🧪 Testing Scenarios

### Test 1: Basic Queue Operation
1. Add 3 Normal customers
2. Verify FIFO order
3. Serve customers one by one

### Test 2: Priority Handling
1. Add Normal, VIP, and Emergency customers
2. Verify Emergency is served first
3. Verify VIP is served before Normal

### Test 3: Priority Change
1. Add a Normal customer
2. Change priority to VIP
3. Verify position changes in queue

## 📚 Code Files Explanation

### app.py
Main Flask application with routes for admin and customer interfaces.

### database.py
Handles all database operations:
- Creating tables
- Adding customers
- Retrieving queue
- Updating priorities
- Serving customers

### queue_logic.py
Business logic for queue management:
- Getting queue status with positions
- Calculating statistics
- Managing priorities

### init_db.py
Database initialization script - creates the database and tables.

## 🎓 Viva Questions & Answers

**Q: Why Flask instead of Django?**
A: Flask is lightweight, easier to learn, and perfect for small academic projects.

**Q: How does priority queue work?**
A: SQL ORDER BY sorts by priority_value DESC (highest first), then created_at ASC (FIFO).

**Q: Why SQLite?**
A: No installation needed, single file, perfect for academic demonstrations.

**Q: How is FIFO maintained?**
A: Using the created_at timestamp column with ASC ordering within same priority.

**Q: How does automatic counter assignment work?**
A: When serving a customer, the system finds the first available counter, assigns the customer to it, updates the customer record with counter_number, and marks the counter as busy.

**Q: How does the customer search feature work?**
A: It accepts either a customer ID (exact numeric match) or name (partial text match using SQL LIKE). It searches only waiting customers and calculates their position in the queue.

**Q: What statistics are tracked?**
A: We track total customers served, breakdown by priority type (Normal/VIP/Emergency), percentage distribution, current queue status, and counter utilization rates.

**Q: How many service counters are there?**
A: The system has 5 service counters that are initialized automatically when the database is created. Each counter can be in 'available' or 'busy' status.

## 🔧 Future Enhancements

- Token number generation
- SMS/Email notifications
- Multiple counter support
- Estimated wait time
- Customer appointment booking
- Analytics dashboard
- Export queue data to Excel

## 👥 Contributors

This is an academic project for educational purposes.

## 📝 License

This project is for academic use only.

## 📞 Support

For questions or issues, please refer to the Flask documentation:
- Flask: https://flask.palletsprojects.com/
- SQLite: https://www.sqlite.org/docs.html

---

**Happy Learning! 🎓**
