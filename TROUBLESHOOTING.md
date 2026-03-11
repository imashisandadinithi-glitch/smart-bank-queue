# 🔧 Troubleshooting Guide

## Common Issues and Solutions

### Issue 1: "No customer found with ID/Name: X"

**Problem:** When you search for a customer, you get "No customer found" message.

**Possible Causes:**
1. **No customers in database** - The database might be empty
2. **Wrong ID** - The ID you're searching for doesn't exist
3. **Customer was deleted** - If you cleared served customers, they're removed

**Solutions:**

#### Solution 1: Check if customers exist
1. Login as admin
2. Click **"📋 All Customers"** button
3. This shows ALL customers in the database with their IDs
4. Use the correct ID from this list to search

#### Solution 2: Add test customers
1. Click **"➕ Add Customer"**
2. Add a few customers with different priorities
3. Note their names
4. Now search by their name or check All Customers page for their ID

#### Solution 3: Check the queue
If you see "1 Total Waiting" but can't find the customer:
1. Go to dashboard
2. Look at the "Current Queue" table
3. Note the customer ID in the first column
4. Use that ID to search

---

### Issue 2: Search shows "SERVED" customers

**This is normal!** The search now shows both:
- ⏳ **WAITING** customers (in queue with position)
- ✅ **SERVED** customers (already served, no longer in queue)

This helps you:
- Track customer history
- Verify if customer was already served
- See when they were served and at which counter

---

### Issue 3: Can't find customer by name

**Problem:** Searching by name returns no results.

**Solutions:**
1. **Check spelling** - Search is case-insensitive but spelling must be close
2. **Try partial name** - Search "John" instead of "John Smith"
3. **Use ID instead** - Go to "All Customers" page and find their ID
4. **Check if deleted** - If you cleared served customers, they're gone

**Name Search Examples:**
- Searching "john" will find: "John", "Johnny", "Johnson"
- Searching "smith" will find: "Smith", "Smithson", "John Smith"

---

### Issue 4: Database is empty (no customers at all)

**Solution - Add sample customers:**

1. **Quick Test Customer:**
   - Name: Test User
   - Phone: 1234567890
   - Priority: Normal

2. **Add Multiple Customers:**
   ```
   Customer 1: Alice Johnson, 555-0001, Normal
   Customer 2: Bob Smith, 555-0002, VIP
   Customer 3: Charlie Brown, 555-0003, Emergency
   Customer 4: Diana Prince, 555-0004, Normal
   Customer 5: Eve Wilson, 555-0005, VIP
   ```

3. **Now try searching:**
   - Search "2" → Should find Bob Smith (VIP)
   - Search "alice" → Should find Alice Johnson
   - Search "smith" → Should find Bob Smith

---

### Issue 5: Want to start fresh

**Reset the Database:**

**Method 1: Delete database file**
1. Stop the application (Ctrl+C)
2. Delete the file: `bank_queue.db`
3. Run: `python init_db.py`
4. Run: `python app.py`
5. Fresh database with 5 empty counters!

**Method 2: Use "Clear Served"**
1. This only removes served customers
2. Waiting customers remain
3. Good for cleaning up without full reset

---

### Issue 6: Counter not assigning

**Problem:** Customer served but no counter assigned.

**Solution:**
1. Check if all 5 counters are busy
2. Free up a counter by clicking "Free Counter"
3. Now try "Serve Next" again
4. Customer should be assigned to the freed counter

---

### Issue 7: Search results look wrong

**Problem:** Customer shows wrong position or status.

**Possible Cause:** Database needs refresh

**Solution:**
1. Click "Refresh" in browser (F5)
2. Or logout and login again
3. Database updates in real-time but browser may cache

---

## Testing Tips

### How to properly test search:

1. **Setup Test Data:**
   ```
   Add Customer: ID 1, Name "Test A", Priority Normal
   Add Customer: ID 2, Name "Test B", Priority VIP  
   Add Customer: ID 3, Name "Test C", Priority Emergency
   ```

2. **Test Search by ID:**
   - Search "1" → Should find Test A (Position will depend on priority)
   - Search "2" → Should find Test B
   - Search "3" → Should find Test C (Position 1, Emergency first!)

3. **Test Search by Name:**
   - Search "Test" → Should find all three
   - Search "Test A" → Should find only first one
   - Search "a" → Should find Test A

4. **Test After Serving:**
   - Serve next customer (Emergency goes first)
   - Search "3" → Should now show "SERVED" status
   - Should show which counter served them

5. **Test After Clearing:**
   - Click "Clear Served"
   - Search for served customer ID
   - Should show "No customer found" (they're deleted)

---

## Understanding Search Behavior

### What Search Does:

✅ **Searches ALL customers** (both waiting and served)
✅ **Shows current status** (Waiting or Served)
✅ **Shows queue position** (if waiting)
✅ **Shows counter and time** (if served)
✅ **Works with partial names** (case-insensitive)
✅ **Works with exact IDs**

### What Search Does NOT Do:

❌ Does NOT search deleted customers (cleared from database)
❌ Does NOT search by phone number (feature not implemented)
❌ Does NOT show customers from previous sessions if database was reset

---

## Quick Debugging Checklist

When search doesn't work:

- [ ] Check "All Customers" page - are there any customers?
- [ ] Check dashboard stats - does "Total Waiting" show a number?
- [ ] Try searching by ID from the "All Customers" page
- [ ] Try adding a new customer and searching immediately
- [ ] Check if you accidentally cleared all customers
- [ ] Refresh the browser page (F5)
- [ ] Check terminal for error messages

---

## Getting IDs for Search

**Method 1: All Customers Page** (Easiest!)
1. Click "📋 All Customers"
2. See complete list with IDs
3. Copy any ID to search

**Method 2: Dashboard Queue Table**
1. Look at "Current Queue" table
2. First column has Position, but hover shows ID
3. Or add customer and note the flash message

**Method 3: Browser Console** (Advanced)
1. Right-click page → Inspect
2. Go to Console tab
3. Any database errors will show here

---

## Example Search Workflow

**Scenario: Customer calls asking position**

1. **Customer says:** "Hi, my name is John Smith"
2. **You do:**
   - Go to Search page
   - Type "john"
   - Click Search
3. **Results show:**
   - John Smith, ID: 5, Priority: Normal
   - Position: 7 (6 customers ahead)
   - Status: Waiting
4. **You tell customer:** "You're number 7 in queue, about 6 customers ahead of you"

**Scenario: Customer gives ID**

1. **Customer says:** "My ticket number is 12"
2. **You do:**
   - Go to Search page
   - Type "12"
   - Click Search
3. **Results show:**
   - Customer ID 12: Bob Johnson
   - Status: Served ✅
   - Served at: Counter 3
   - Served time: 2:30 PM
4. **You tell customer:** "You were already served at Counter 3 at 2:30 PM"

---

## Still Having Issues?

### Check these files:

1. **bank_queue.db** - Database file should exist in project folder
2. **Terminal output** - Look for error messages
3. **Browser console** - Check for JavaScript errors

### Common error messages:

**"No module named 'flask'"**
→ Run: `pip install flask`

**"Database is locked"**
→ Close all other programs accessing the database
→ Restart the application

**"Table customers has no column named..."**
→ Delete bank_queue.db
→ Run: `python init_db.py`

---

**If none of these solutions work, delete the database file and start fresh!**

```bash
# Windows
del bank_queue.db
python init_db.py
python app.py

# Mac/Linux
rm bank_queue.db
python3 init_db.py
python3 app.py
```

---

**Remember:** The search feature is working correctly! The "No customer found" message means there really is no customer with that ID/name in the database. Use the "All Customers" page to see what actually exists.
