# API and Bot Scraper Integration

This project integrates a Flask API with a Selenium bot scraper to create a simple anonymized version of the original project.

## 🏗️ Project Structure
```
anonymized-afya-api/
├── app/                          # Main application code
│   ├── __init__.py               # App package initializer
│   ├── bot/                      # Scraper module
│   │   ├── __init__.py
│   │   └── bot_service.py        # Scraper logic
│   ├── api/                      # Flask API module
│   │   ├── __init__.py
│   │   └── endpoints.py          # API routes
├── config/                       # Centralized configurations
│   ├── __init__.py
│   └── settings.py               # Settings (e.g., CSV path)
├── output/                       # Folder for outputs (e.g., `merged.csv`)
├── requirements.txt              # Project dependencies
├── main.py                       # Application entry-point
└── README.md                     # Project documentation
```

## 🚀 Features

1. **Flask API Endpoints:**
   - **GET `/doctors`**: Lists all doctors (simulated response).
   - **POST `/doctors`**: Adds a doctor to the CSV (future implementation).
   - **GET `/doctors/<crm>`**: Searches for a doctor by CRM via scraper and/or CSV.

2. **Bot Scraper:**
   - Fetches doctor data from configured external sites based on CRM.
   - Uses Selenium and WebDriverManager.

## 🛠️ Setup Instructions
### 1. Clone the Repository
```bash
git clone <repository_url>
cd anonymized-afya-api
```

### 2. Set Up Virtual Environment
For Python (>=3.8):
```bash
python -m venv venv
source venv/bin/activate  # For Unix/Mac
.\venv\Scripts\activate   # For Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python main.py
```
Access the API on `http://127.0.0.1:5000`.

## 🧪 Testing the Endpoints
### 1. Test `/doctors` Endpoint
```bash
curl -X GET http://127.0.0.1:5000/doctors
```
Example Response:
```json
{
  "message": "Listar médicos trabalhando..."
}
```

### 2. Test `/doctors/<crm>` Endpoint
```bash
curl -X GET http://127.0.0.1:5000/doctors/12345
```
Example Response:
```json
{
  "crm": "12345",
  "name": "THOMAZ RINCO"
}
```

## 🌟 Notes
- The bot scraper alternates between two URLs for scraping CRM data.
- Centralized configurations (like the file path for the CSV) are found in `config/settings.py`.

---
**Disclaimer:** This is an anonymized version of the original project designed exclusively for educational or portfolio purposes. Services dependent on external systems, AWS, or HTTPS have been omitted.