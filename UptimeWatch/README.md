# UptimeWatch

A website monitoring system built with Python, Flask, and MySQL.

## Features

- Add and monitor websites
- Check website availability
- Measure response time
- Track HTTP status codes
- View monitoring history
- Calculate website uptime
- Automatically monitor websites every 60 seconds
- Delete monitored websites

## Technologies

- Python
- Flask
- MySQL
- Requests
- APScheduler
- HTML and CSS

## Project Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create the MySQL database and tables using:

   database/schema.sql

5. Copy .env.example to .env.
6. Update the database credentials in .env.
7. Start the Flask application:

   python app/app.py

8. Open http://127.0.0.1:5000 in your browser.

## Configuration

Database credentials are stored in the local .env file and should never be committed to GitHub.
