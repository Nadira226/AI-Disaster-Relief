# 🆘 AI Disaster Relief Volunteer Coordinator

A Django-based disaster management web application that uses AI to automatically match volunteers to relief tasks during emergencies.

---

## 🌟 Live Demo

> Run locally — see setup instructions below.

---

## 📌 One-Line Description

> "An AI-powered Django web application where volunteers register with their skills and location, and AI automatically assigns the most suitable nearby volunteer to disaster relief tasks — with real-time map tracking, email notifications, and resource management."

---

## ✨ Key Features

| Feature | Description |
|--------|-------------|
| 🤖 AI Volunteer Matching | Groq API (Llama 3.3) automatically selects the best volunteer based on skill and location |
| 🗺️ Live Map | Leaflet.js interactive map showing volunteer locations and disaster areas in real-time |
| 📧 Email Notification | Automatic Gmail notification sent to assigned volunteer with task details |
| 👥 Role-Based Auth | Admin and Volunteer roles with separate dashboards and access control |
| 📦 Resource Tracking | Track food, water, medicine, and blanket stocks with low-stock alerts |
| 🤖 DisasterCare AI | AI chatbot providing emergency first aid and disaster survival guidance |
| 📋 Task Management | Admin creates tasks, AI assigns volunteers, volunteers update task status |
| 🔐 Login System | Secure login and registration with Django built-in authentication |

---

## 🛠️ Tech Stack

### Backend
- **Python 3.14**
- **Django 6.0** — Web framework
- **SQLite** — Database (development)

### AI & APIs
- **Groq API** — Llama 3.3-70b-versatile model for volunteer matching and chatbot
- **Gmail SMTP** — Email notifications via Django email backend

### Frontend
- **Bootstrap 5.3** — Responsive UI
- **Leaflet.js** — Interactive map
- **CSS Animations** — Sunset themed glassmorphism design

---

## 🚀 Project Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/disaster-relief.git
cd disaster-relief
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create `.env` File
```env
GROQ_API_KEY=your_groq_api_key
EMAIL_HOST_USER=yourgmail@gmail.com
EMAIL_HOST_PASSWORD=your_gmail_app_password
```

### 5. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create Admin Account
```bash
python manage.py createsuperuser
```

### 7. Run Server
```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000/`

---

## 📁 Project Structure
