# CineBook

Movie ticket booking web app built with Flask and MySQL. Four-step flow: theatre → movie → showtime → seat map, then confirmation and a bookings dashboard.

## Setup
1. `pip install -r requirements.txt`
2. Create the database: `CREATE DATABASE MovieTicketDB;` then run `schema.sql`
3. Set environment variables (see `.env.example`):
   - Linux/Mac: `export DB_PASSWORD=yourpassword SECRET_KEY=something`
   - Windows (PowerShell): `$env:DB_PASSWORD="yourpassword"`
4. `python app.py` and open http://127.0.0.1:5000

## Stack
Python, Flask, MySQL, HTML/Jinja templates
