# AutoScout

AutoScout is a full-stack web application that tracks product prices, stores historical data, and notifies you when a deal is good.

## Features

- **Scraper**: Pulls product name, price, URL, and date from a given site
- **Database**: Stores scraped data with historical records per product
- **Rule-based deal check**: Mark as "Good Deal" if price drops below a set threshold
- **Frontend dashboard**: Shows table of products with price, status, and "Good Deal" flag

## Tech Stack

### Backend
- Python with FastAPI (ASGI)
- SQLite via SQLAlchemy
- BeautifulSoup for web scraping

### Frontend
- React
- TailwindCSS

### Notifications
- Email and console logs

## API Routes

- `GET /products` → List all tracked products and latest price
- `POST /products` → Add a new product URL to track
- `GET /products/{id}/history` → Get full price history for one product

## Environment Requirements

- **Backend**: Python 3.9
- **Frontend**: Node.js 16.x

## Setup Instructions

### Automatic Setup (Recommended)

Use the provided setup script to install all dependencies and set up the environment:

```
./setup_environment.sh
```

This script will:
1. Install Python 3.9 and Node.js 16 using Homebrew
2. Set up the backend virtual environment and install dependencies
3. Set up the frontend and install dependencies

### Manual Setup

#### Backend Setup

1. Install Python 3.9 (if not already installed)

2. Navigate to the backend directory:
   ```
   cd backend
   ```

3. Create a virtual environment (if not already created):
   ```
   python3.9 -m venv venv
   ```

4. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`

5. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

6. Run the backend server:
   ```
   uvicorn app.main:app --reload
   ```

7. The API will be available at http://localhost:8000
   - API documentation: http://localhost:8000/docs

#### Frontend Setup

1. Install Node.js 16.x (if not already installed)

2. Navigate to the frontend directory:
   ```
   cd frontend
   ```

3. Install dependencies:
   ```
   npm install
   ```

4. Run the development server:
   ```
   npm run dev
   ```

5. The frontend will be available at http://localhost:3000

## Project Structure

```
autoscout/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── scraper.py
│   │   └── routers/
│   │       ├── __init__.py
│   │       ├── products.py
│   │       └── history.py
│   ├── requirements.txt
│   └── venv/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.jsx
│   ├── package.json
│   └── tailwind.config.js
└── README.md
```