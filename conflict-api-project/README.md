# Conflict Monitoring API

A FastAPI application to track conflict events, risk scores, and user feedback.

## Features
- JWT-based authentication
- Admin role for sensitive operations
- CRUD operations for conflict data
- User feedback submission
- Async average risk score computation
- Auto-load sample CSV on startup

## Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/conflict-monitoring-api.git
cd conflict-monitoring-api

2. Create a virtual environment:
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

3. Install dependencies:
pip install -r requirements.txt

4. Run the API:
uvicorn app.main:app --reload


## SetupAdmin Deatils
Default Admin

Username: admin
Password: admin123

## API Documenatation
Swagger OpenAPI Documenatation:
http://127.0.0.1:8000/docs