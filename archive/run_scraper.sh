#!/bin/bash
# Simple Glassdoor Scraper Launcher

# Start Chrome with remote debugging (runs in background)
echo "Starting Chrome with remote debugging..."
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
    --remote-debugging-port=9222 \
    --user-data-dir=/tmp/chrome_debug_profile &

# Wait for Chrome to start
echo "Waiting 5 seconds for Chrome to start..."
sleep 5

# Run the Python scraper
echo "Starting Glassdoor scraper..."
echo "IMPORTANT: Navigate to your Glassdoor page in the Chrome window that just opened!"
echo "The script will begin scraping automatically..."
echo ""
python3 expose_jobs_deep.py