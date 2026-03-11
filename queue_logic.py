"""
Queue Management Logic
This file contains the business logic for queue management
"""

from database import (
    get_all_waiting_customers,
    serve_next_customer,
    add_customer_to_db,
    update_customer_priority
)

def get_queue_status():
    """
    Get current queue with position numbers
    
    Returns:
        List of dictionaries with customer info and their position
    """
    waiting_customers = get_all_waiting_customers()
    
    queue_status = []
    position = 1
    
    for customer in waiting_customers:
        queue_status.append({
            'position': position,
            'id': customer['id'],
            'name': customer['name'],
            'phone': customer['phone'],
            'priority_type': customer['priority_type'],
            'created_at': customer['created_at']
        })
        position += 1
    
    return queue_status

def get_customer_position(customer_id):
    """
    Find a specific customer's position in the queue
    
    Args:
        customer_id: ID of the customer
    
    Returns:
        Position number or None if not in queue
    """
    queue = get_queue_status()
    
    for customer in queue:
        if customer['id'] == customer_id:
            return customer['position']
    
    return None

def add_new_customer(name, phone, priority_type):
    """
    Add a new customer to the queue
    
    Args:
        name: Customer name
        phone: Phone number
        priority_type: "Normal", "VIP", or "Emergency"
    
    Returns:
        True if successful, False otherwise
    """
    # Validate priority type
    valid_priorities = ["Normal", "VIP", "Emergency"]
    if priority_type not in valid_priorities:
        return False
    
    # Add to database
    return add_customer_to_db(name, phone, priority_type)

def serve_customer():
    """
    Serve the next customer in queue
    
    Returns:
        Dictionary with served customer info or None if queue empty
    """
    served = serve_next_customer()
    
    if served:
        return {
            'id': served['id'],
            'name': served['name'],
            'priority_type': served['priority_type']
        }
    
    return None

def change_priority(customer_id, new_priority):
    """
    Change a customer's priority
    
    Args:
        customer_id: ID of the customer
        new_priority: "Normal", "VIP", or "Emergency"
    
    Returns:
        True if successful, False otherwise
    """
    valid_priorities = ["Normal", "VIP", "Emergency"]
    if new_priority not in valid_priorities:
        return False
    
    return update_customer_priority(customer_id, new_priority)

def get_queue_statistics():
    """
    Get statistics about the current queue
    
    Returns:
        Dictionary with queue stats
    """
    queue = get_queue_status()
    
    total = len(queue)
    normal_count = sum(1 for c in queue if c['priority_type'] == 'Normal')
    vip_count = sum(1 for c in queue if c['priority_type'] == 'VIP')
    emergency_count = sum(1 for c in queue if c['priority_type'] == 'Emergency')
    
    return {
        'total': total,
        'normal': normal_count,
        'vip': vip_count,
        'emergency': emergency_count
    }

def get_next_customer():
    """
    Get the next customer who will be served (without actually serving them)
    
    Returns:
        Dictionary with next customer info, or None if queue is empty
    """
    queue = get_queue_status()
    
    if queue and len(queue) > 0:
        # First customer in the queue (highest priority, earliest time)
        next_customer = queue[0]
        return {
            'id': next_customer['id'],
            'name': next_customer['name'],
            'priority_type': next_customer['priority_type'],
            'position': next_customer['position']
        }
    
    return None

def search_customer_in_queue(search_term):
    """
    Search for a customer and return their info
    
    Args:
        search_term: Customer ID or Name
    
    Returns:
        Dictionary with customer info and position (if waiting), or None if not found
    """
    from database import search_customer
    
    results = search_customer(search_term)
    
    if not results:
        return None
    
    # Get the queue to find position for waiting customers
    queue = get_queue_status()
    
    # Process results
    found_customers = []
    for customer in results:
        customer_data = {
            'id': customer['id'],
            'name': customer['name'],
            'phone': customer['phone'],
            'priority_type': customer['priority_type'],
            'status': customer['status'],
            'created_at': customer['created_at'],
            'position': None,
            'counter_number': customer['counter_number'] if 'counter_number' in customer.keys() else None,
            'served_at': customer['served_at'] if 'served_at' in customer.keys() else None
        }
        
        # If customer is waiting, find their position
        if customer['status'] == 'waiting':
            for q_customer in queue:
                if q_customer['id'] == customer['id']:
                    customer_data['position'] = q_customer['position']
                    break
        
        found_customers.append(customer_data)
    
    return found_customers
