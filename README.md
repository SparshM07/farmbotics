<<<<<<< HEAD
# Digital Farm Management Portal

A comprehensive web application for implementing biosecurity measures in pig and poultry farms.

## Features

- **User Authentication**: Register new users and login for existing users
- **Animal Management**: Add, track, and manage farm animals with detailed information
- **QR Code Generation**: Generate unique QR codes for each animal with print option
- **Data Visualization**: View farm data through interactive charts and tables
- **MongoDB Integration**: Cloud database storage using MongoDB Atlas

## Technology Stack

- **Backend**: Python Flask
- **Database**: MongoDB Atlas
- **Frontend**: HTML, CSS, JavaScript with Bootstrap
- **Authentication**: Flask-Login
- **Data Visualization**: Plotly.js and Matplotlib
- **QR Code Generation**: qrcode library

## Setup Instructions

### 1. Environment Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. MongoDB Atlas Configuration
1. Create a MongoDB Atlas account
2. Create a new cluster
3. Get your connection string
4. Create a `.env` file with your MongoDB URI

### 3. Environment Variables
Create a `.env` file in the project root:
```
MONGODB_URI=your_mongodb_connection_string
SECRET_KEY=your_secret_key_here
```

### 4. Run the Application
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
digital-farm-management/
├── app.py                    # Main Flask application file
├── requirements.txt          # Python dependencies (✅ installed)
├── .env.example             # Environment variables template
├── BEGINNER_GUIDE.md        # Complete step-by-step guide for beginners
├── MONGODB_SETUP.md         # MongoDB Atlas setup instructions
├── start_server.sh          # Quick launch script
├── templates/               # HTML templates
│   ├── base.html           # Base template with navigation
│   ├── index.html          # Homepage
│   ├── register.html       # User registration
│   ├── login.html          # User login
│   ├── dashboard.html      # Farm dashboard
│   ├── add_animal.html     # Add new animals
│   ├── view_animal.html    # Animal details
│   ├── analytics.html      # Data visualization
│   └── print_qr.html       # QR code printing
├── static/                  # CSS, JS, and static files
│   ├── css/style.css       # Custom styling
│   └── js/main.js          # JavaScript functionality
├── .github/                 # GitHub configuration
│   └── copilot-instructions.md
├── .venv/                   # Python virtual environment (✅ ready)
└── __pycache__/            # Python cache files
```

## Usage

1. **Register/Login**: Create an account or login to access the portal
2. **Add Animals**: Record animal details including age, breed, vaccination dates
3. **Generate QR Codes**: Each animal gets a unique QR code for identification
4. **View Analytics**: Access charts and tables showing farm statistics
5. **Manage Data**: Update animal information and track health records

## Contributing

This project is designed for farmers to implement biosecurity measures effectively. Contributions are welcome!
=======
# farmbotics
>>>>>>> 6b9173d7923aff7e2ed699f3015e29a14875f322
