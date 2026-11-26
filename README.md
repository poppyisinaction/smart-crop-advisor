# Smart Crop Advisor AI 🌾

> **Next-Generation AI Precision Agriculture & Agronomic Decision Support Platform**

Smart Crop Advisor AI is a commercial-grade, full-stack agricultural web platform built with **Python 3.12**, **Django**, **Bootstrap 5**, **Chart.js**, and modular AI services. It empowers farmers, agronomists, and agricultural researchers to evaluate soil chemistry, select high-yield crops, budget fertilizers, screen leaf diseases, and consult with a 24/7 AI agronomist.

---

## 🚀 Key Modules & Capabilities

1. **🌾 AI Crop Recommendation Engine**
   - Inputs: Nitrogen (N), Phosphorus (P), Potassium (K), Soil pH, Temperature, Relative Humidity, Seasonal Rainfall, Soil Classification, and Location.
   - Evaluates multi-dimensional Euclidean compatibility against ICAR & FAO agronomic field envelopes across 22+ benchmark crops.
   - Outputs primary recommended crop, confidence match percentage, runner-up alternatives, duration in days, water requirements, and tailored basal nutrition.

2. **🔬 Soil Health & Fertility Diagnostics**
   - Analyzes NPK availability against standard soil laboratory thresholds.
   - Computes a composite **0 - 100 Soil Health Index** with health grading (A to D).
   - Visualizes soil nutrient status using **Chart.js Radar & Bar Dials**.
   - Formulates actionable soil amendment protocols (e.g. agricultural lime for acidity, gypsum for alkalinity, green manuring for organic carbon).

3. **🧪 Fertilizer Calculator & Split Dose Schedule**
   - Computes crop-specific nutrient deficits against target crop standards.
   - Recommends optimal commercial formulations (Neem-Coated Urea, DAP, MOP, SSP) and organic alternatives (Vermicompost, bio-inoculants).
   - Generates stage-by-stage split application schedules (Basal, Active Tillering, Panicle/Flower initiation) with explicit safety handling precautions.

4. **🦠 Crop Disease Leaf Scanner & Diagnostics**
   - Drag-and-drop leaf image upload with instant client-side preview and file validation (MIME, size < 5MB).
   - Pathological vision evaluation detecting early blight, late blight, blast, powdery mildew, rusts, and healthy status.
   - Displays symptoms, cultural prevention, organic biological controls, and targeted chemical treatments.

5. **🌦️ Agro-Meteorological Weather Radar**
   - Live weather lookup by district/city via backend OpenWeatherMap API integration.
   - Atmospheric metrics: Temperature, Feels-like, Humidity, Precipitation, Wind speed, and Pressure.
   - Real-time operational farming advisories: Chemical spraying windows, evaporation-based irrigation alerts, and fungal infection risk forecasts.
   - Transparent error handling when live weather APIs are unconfigured or offline.

6. **🤖 24/7 AI Agricultural Chatbot**
   - Floating persistent assistant accessible throughout the entire platform.
   - Dedicated full-page consultation studio with session persistence and context memory.
   - Integrates with Gemini / OpenAI LLM APIs using backend environment variables.
   - Robust built-in Agronomic Expert Fallback Knowledge Engine with integrated Krishi Vigyan Kendra (KVK) verification disclaimers.

7. **📚 Agricultural Knowledge Hub & Crop Catalog**
   - Articles covering soil acidity, 4R fertilizer stewardship, and IPM protocols.
   - Encyclopedia catalog for crops detailing optimal agronomic envelopes.

8. **🌓 Theme Switcher & Modern UI**
   - Dark mode toggle with persistent state in `localStorage`.
   - Responsive Bootstrap 5 layout with dedicated sidebar navigation on dashboard pages.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend** | HTML5, CSS3 (Custom Variables), Vanilla JavaScript, Bootstrap 5.3, Font Awesome 6, Chart.js 4 |
| **Backend** | Python 3.12, Django 5.x / 6.x, Django ORM, WhiteNoise |
| **Database** | SQLite3 (Local Development) / PostgreSQL (Production via `DATABASE_URL`) |
| **AI & APIs** | Google Gemini API / OpenAI API / OpenWeatherMap API + Agronomic Expert Engines |
| **Production** | Gunicorn WSGI, WhiteNoise static compression, Render deployment blueprint |

---

## 📁 Project Architecture

```
smart_crop_advisor/
├── manage.py
├── requirements.txt
├── Procfile
├── render.yaml
├── build.sh
├── .env.example
├── .gitignore
├── README.md
├── smartcrop/               # Root project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                # User authentication & farm profiles
├── dashboard/               # Dashboard, landing page, knowledge hub
│   └── management/commands/ # Seed command (seed_agricultural_data)
├── crops/                   # Crop recommendation engine & catalog
├── soil/                    # Soil health diagnostics & Chart.js dials
├── fertilizer/              # Fertilizer deficiency calculator & schedules
├── disease/                 # Leaf image disease diagnostics
├── chatbot/                 # Floating & dedicated AI agronomist chatbot
├── weather/                 # Agro-meteorological radar
├── static/
│   ├── css/style.css        # Custom theme & dark mode stylesheet
│   └── js/main.js           # Theme toggle, floating chatbot, image previews
└── templates/
    ├── base/                # base.html, dashboard_base.html
    ├── accounts/
    ├── dashboard/
    ├── crops/
    ├── soil/
    ├── fertilizer/
    ├── disease/
    ├── weather/
    └── chatbot/
```

---

## 💻 Local Setup & Installation

### 1. Prerequisites
- Python 3.10+ installed
- Git installed

### 2. Clone the Repository & Navigate
```bash
git clone https://github.com/your-username/smart-crop-advisor-ai.git
cd smart-crop-advisor-ai
```

### 3. Create & Activate a Virtual Environment
**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Open `.env` and set your preferred keys (optional):
```ini
SECRET_KEY=django-insecure-smartcrop-ai-adv-dev-key-change-in-prod-8f92j1h4
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
# GEMINI_API_KEY=your_gemini_key_here
# OPENWEATHER_API_KEY=your_openweather_key_here
```

### 6. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Seed Initial Agricultural Data & Default Accounts
```bash
python manage.py seed_agricultural_data
```
This populates benchmark crops, knowledge articles, and creates two pre-configured accounts:
- **Demo Farmer:** Username: `farmer_demo` | Password: `FarmerPassword123!`
- **Superuser Admin:** Username: `admin` | Password: `AdminPassword123!`

### 8. Collect Static Files
```bash
python manage.py collectstatic --no-input
```

### 9. Run the Development Server
```bash
python manage.py runserver
```
Visit **http://127.0.0.1:8000** in your browser.

---

## 🧪 Running Automated Tests

Run the comprehensive unit and integration test suite:
```bash
python manage.py test dashboard
```
Expected output:
```
Ran 8 tests in ~6s
OK
System check identified no issues (0 silenced).
```

---

## ☁️ Deployment Guide

### Option 1: One-Click Deployment on Render via GitHub

1. **Push your code to a new GitHub repository:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit of Smart Crop Advisor AI"
   git branch -M main
   git remote add origin https://github.com/<your-username>/smart-crop-advisor-ai.git
   git push -u origin main
   ```

2. **Log into Render ([render.com](https://render.com)):**
   - Click **New +** > **Blueprint**.
   - Connect your `smart-crop-advisor-ai` GitHub repository.
   - Render will detect `render.yaml` automatically, setting up:
     - Free PostgreSQL database (`smartcrop-postgres`)
     - Python Web Service (`smart-crop-advisor-ai`) running `gunicorn smartcrop.wsgi:application`
     - Static assets served via WhiteNoise

3. **Configure Environment Variables in Render Dashboard:**
   - Under your Web Service **Environment** tab, set:
     - `PYTHON_VERSION`: `3.12.0`
     - `DEBUG`: `False`
     - `ALLOWED_HOSTS`: `.onrender.com`
     - `GEMINI_API_KEY`: *(Optional)* Your Gemini API key
     - `OPENWEATHER_API_KEY`: *(Optional)* Your OpenWeatherMap key
   - Click **Manual Deploy** > **Deploy latest commit**.

4. **Verify Deployment:**
   - Open your Render web service URL (e.g. `https://smart-crop-advisor-ai.onrender.com`).
   - Log in using `admin` / `AdminPassword123!` or register a new farmer account.

---

## 🔒 Security Best Practices Implemented

- **CSRF Protection:** Enabled on all state-altering forms and AJAX API requests using Django CSRF tokens.
- **Input Validation & Sanitization:** Strict bounds checking on all soil nutrient and environmental parameters.
- **Secure File Uploads:** Uploaded leaf images are verified for MIME integrity, extension allowlist, and 5MB size ceilings.
- **Environment Isolation:** Secrets and API keys are strictly loaded via `.env` and `django-environ`/`python-dotenv`.
- **Protected Views:** Dashboard and diagnostic result endpoints are guarded by `@login_required` decorators.

---

## 📄 License
This project is licensed under the MIT License for agricultural development and education.
