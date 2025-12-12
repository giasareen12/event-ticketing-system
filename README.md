# Event Ticketing System

CS348 Database Project - Stage 3

## Description
Event ticketing system similar to Ticketmaster, built with Python Flask and PostgreSQL.

## Features
- CRUD operations for events
- Dynamic filtering and reporting
- SQL injection protection
- Transaction management
- Database indexes for performance

## Technology Stack
- Backend: Python with Flask
- Database: PostgreSQL
- Database Driver: psycopg2

## Setup Instructions

### Prerequisites
- Python 3.8+
- PostgreSQL

### Installation
1. Clone the repository
2. Create virtual environment: `python -m venv venv`
3. Activate: `source venv/bin/activate` (Mac/Linux) or `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Create database: `psql -U postgres -c "CREATE DATABASE event_ticketing;"`
6. Run schema: `psql -U postgres -d event_ticketing -f database/schema.sql`
7. Load data: `psql -U postgres -d event_ticketing -f database/sample_data.sql`

### Run Application
```bash
python app.py
```
Open browser to `http://localhost:5000`

## Project Structure
```
event_ticketing_system/
├── app.py                 # Main Flask application
├── database/
│   ├── schema.sql        # Database schema
│   └── sample_data.sql   # Sample data
├── templates/            # HTML templates
│   ├── index.html
│   ├── events.html
│   ├── event_form.html
│   └── report.html
└── requirements.txt      # Python dependencies
```

## Stage 3 Features
- **SQL Injection Protection:** Parameterized queries and input validation
- **Indexes:** 11 indexes for query optimization
- **Transactions:** Multi-step operations with proper isolation levels

## Author
Gia Sareen
CS348 - Fall 2025
```

### **Create `requirements.txt`**

In PyCharm, create `requirements.txt`:
```
flask==3.0.0
psycopg2-binary==2.9.9
