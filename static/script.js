/**
 * JavaScript for Customer View
 * Simple functions for better user experience
 */

// Refresh the page to get latest queue status
function refreshPage() {
    location.reload();
}

// Auto-refresh every 10 seconds for customer view
// This keeps the "Now Serving" display updated
if (window.location.pathname === '/customer' || window.location.pathname === '/') {
    setInterval(function() {
        location.reload();
    }, 10000); // 10 seconds
}

// Show current time
function updateTime() {
    const now = new Date();
    const timeString = now.toLocaleTimeString();
    console.log('Current time:', timeString);
}

// Call updateTime every second
setInterval(updateTime, 1000);

// Confirm before clearing served customers
function confirmClear() {
    return confirm('Are you sure you want to clear all served customers?');
}

// Add visual notification when page auto-refreshes
let lastRefreshTime = new Date();
window.addEventListener('load', function() {
    const timeSinceRefresh = new Date() - lastRefreshTime;
    if (timeSinceRefresh < 1000) {
        console.log('Page auto-refreshed to show latest queue status');
    }
});
