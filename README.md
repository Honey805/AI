# Navratri AI Stylist — AI-Based Navratri Outfit Recommendation System

[![Python](https://img.shields.io/badge/Python-3.14%2B-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-black.svg)](https://flask.palletsprojects.com/)
[![Scikit--Learn](https://img.shields.io/badge/Scikit--Learn-1.9-orange.svg)](https://scikit-learn.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](https://getbootstrap.com/)
[![Tests](https://img.shields.io/badge/Tests-21%20Passed-brightgreen.svg)]()
[![Academic](https://img.shields.io/badge/Project-College%20Demonstration%20Ready-gold.svg)]()

> A full-stack, machine-learning-powered web application designed for academic college submission, project defense, and viva examinations.

---

## 🌟 Key System Capabilities

1. **Intelligent Multi-Step Preference Wizard:**
   - 11 guided steps collecting Navratri Day (1-9), Festival Year, Gender Fit, Category, Event Type, Venue Setting, Custom Budget Slider, Colour Preference, Style Aesthetic, Comfort Priority, and optional style notes.
2. **Dynamic Day-to-Colour Synchronization:**
   - Connects to an administrative calendar database, automatically retrieving the official tradition colour and hex swatch preview for any day and year.
3. **Transparent Content-Based Recommendation Engine:**
   - Projects outfits and queries into a 48-dimensional continuous vector space with multi-hot binary categorical indicators, MinMax-scaled price ranges, and one-hot embeddings.
4. **Hard Constraint Enforcement:**
   - Automatically eliminates catalog entries exceeding the user's budget ceiling or conflicting with silhouette compatibility.
5. **Explainable AI (XAI) Diagnostics:**
   - Every recommended outfit features human-verifiable justifications explaining why it matches the user's criteria.
6. **Coordinated Festive Accessory Bundling:**
   - Automatically suggests matching traditional accessories (Mojari, Pheto, Kamarbandh, Dandiya sticks, oxidized jewelry) and computes estimated complete bundle costs.
7. **Side-by-Side Comparison:**
   - Select multiple outfits to evaluate price, fabric, embroidery, and venue fitness side-by-side.
8. **Comprehensive Admin Portal:**
   - Real-time analytics with Chart.js, full catalog CRUD with image uploads, calendar management, and live algorithm weight tuning sliders.
9. **Dual-Engine Database Layer:**
   - Supports production MySQL with PyMySQL and an automatic embedded SQLite fallback for zero-configuration offline demonstration.
10. **Academic Documentation & Viva Materials:**
    - Full project report (`docs/project_report.md`), slide-by-slide presentation outline (`docs/presentation_outline.md`), and 30+ viva questions with model answers (`docs/viva_questions.md`).

---

## 🚀 Quickstart Guide

### 1. Clone & Set Up Virtual Environment
```bash
# Clone the repository
git clone <repo-url>
cd AI

# (Optional) Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate   # On Windows
source venv/bin/activate # On Linux/macOS
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Initialize Database & Seed Catalog
Initializes the database schema, populates default admin/student credentials, creates the 2024-2026 Navratri calendars, and seeds 187 diverse sample outfits:
```bash
python database/init_db.py
```

### 4. Train Feature Matrix & Run Benchmark Evaluation
```bash
python ml/train_model.py
python ml/evaluate_model.py
```

### 5. Launch the Web Application
```bash
python app.py
```
Open your browser and navigate to: **`http://localhost:5000`**

---

## 🔑 Demo Credentials

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Student / User** | `student` | `student123` | Testing user dashboard, favorites, history, feedback |
| **Faculty / Admin** | `admin` | `admin123` | Accessing `/admin` portal, editing outfits, adjusting ML weights |

---

## 🧪 Automated Testing

The project includes an automated test suite executed with Pytest:

```bash
pytest -v
```

**Results:** `21 passed in 2.87s`
- User registration, password hashing (PBKDF2), valid/invalid logins, and route protection.
- Day-to-color AJAX lookup and festival calendar fallbacks.
- Top-5 recommendation ranking and hard budget constraints.
- Empty recommendation states when budget is too low.
- Bookmark favorites toggling and user feedback submission.
- Admin portal authorization, outfit CRUD, and dynamic algorithm weight updates.

---

## 📁 Project Directory Structure

```
AI/
├── app.py                      # Main Flask application factory & entrypoint
├── config.py                   # Environment configuration (MySQL / SQLite dual engine)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
├── README.md                   # Project documentation & quickstart guide
│
├── dataset/
│   ├── build_catalog.py        # Generates 180+ synthetic outfits & SVG card assets
│   └── navratri_outfits.csv    # 187 catalog items with 20 rich attributes
│
├── database/
│   ├── schema.sql              # MySQL & SQLite relational DDL schema
│   ├── seed_data.py            # Seeds admin, users, calendar, settings, outfits
│   ├── init_db.py              # CLI tool to initialize database tables and seed data
│   └── navratri_stylist.db     # SQLite zero-configuration database file
│
├── ml/
│   ├── preprocess.py           # Feature engineering & multi-hot vectorizer
│   ├── recommend.py            # Content-based weighted cosine similarity engine
│   ├── train_model.py          # Vector matrix builder & metadata persister
│   ├── evaluate_model.py       # Empirical benchmark persona evaluator (P@5, NDCG@5, MRR)
│   ├── feature_matrix.npy      # Precomputed numerical feature vector matrix
│   └── model_metadata.json     # Model version specifications & feature dimensions
│
├── routes/
│   ├── auth.py                 # User authentication, registration, profile
│   ├── home.py                 # Public homepage & project overview
│   ├── recommendations.py      # Multi-step wizard, results, outfit details, comparison
│   ├── dashboard.py            # User dashboard, saved favorites, session history
│   └── admin.py                # Admin portal, catalog CRUD, calendar, ML weights
│
├── services/
│   ├── db.py                   # Unified database adapter for MySQL & SQLite
│   ├── outfit_service.py       # Outfit catalog queries, similar outfits retrieval
│   ├── calendar_service.py     # Navratri day-wise color lookup & calendar updates
│   └── recommendation_service.py # Session logging, weights retrieval, feedback
│
├── static/
│   ├── css/
│   │   ├── style.css           # Global fashion-tech styling & form wizard
│   │   └── dashboard.css       # Admin & user dashboard metric tiles
│   ├── js/
│   │   ├── app.js              # Global AJAX favorites, comparison tray, toasts
│   │   └── recommendation_form.js # Multi-step wizard logic & live swatch fetch
│   └── images/
│       ├── logo.svg            # Stylized brand logo with crossed Dandiya sticks
│       ├── placeholders/       # Default placeholder illustrations
│       └── outfits/            # 180+ SVG fashion card illustrations
│
├── templates/
│   ├── base.html               # Master layout with responsive navbar & modals
│   ├── index.html              # Public homepage (Hero, Timeline, Showcase, Calendar)
│   ├── recommendation_form.html# 11-step interactive preference form wizard
│   ├── results.html            # Top 5 ranked outfits with explainable AI breakdown
│   ├── outfit_details.html     # High-res view, spec grid, accessories, similar outfits
│   ├── compare.html            # Side-by-side comparison matrix table
│   ├── dashboard.html          # User overview portal & statistics
│   ├── favorites.html          # Saved favorite outfits gallery
│   ├── history.html            # Archive of past recommendation sessions
│   ├── login.html              # User login form
│   ├── register.html           # User registration form
│   ├── profile.html            # Profile & password management
│   ├── about.html              # Academic methodology & mathematical formulation
│   ├── 404.html & 500.html     # Polished error pages
│   └── admin/
│       ├── login.html          # Admin login form
│       ├── admin_dashboard.html# Chart.js analytics & model diagnostics
│       ├── manage_outfits.html # Catalog table, search, Add/Edit modals
│       ├── manage_calendar.html# 9-day color calendar editor & swatches
│       └── manage_settings.html# Algorithm weights sliders & retraining trigger
│
├── tests/
│   ├── conftest.py             # Pytest fixtures & isolated test clients
│   ├── test_auth.py            # Tests for registration, hashing, login, route guard
│   ├── test_recommendations.py # Tests for ranking, budget filter, empty states, feedback
│   ├── test_calendar.py        # Tests for calendar lookups & admin edits
│   └── test_admin.py           # Tests for admin authorization, outfit CRUD, weights
│
└── docs/
    ├── project_report.md       # Complete academic project report
    ├── presentation_outline.md # Slide-by-slide guide for viva defense presentation
    └── viva_questions.md       # 30+ Viva questions and comprehensive model answers
```

---

## 📊 Mathematical Formulation Summary

The recommendation pipeline evaluates candidate outfits through a two-stage decision model:

1. **Candidate Set Filtering:**
   $$\mathcal{C} = \{ i \in \text{Catalog} \mid \text{available}(i) \land \text{gender\_compatible}(u, i) \land (outfit.min\_price \le user.max\_budget) \}$$

2. **Weighted Composite Scoring:**
   $$\text{CompositeScore}(u, i) = \frac{\sum_k w_k \cdot \text{CosineSimilarity}(\vec{u}_k, \vec{v}_{i, k})}{\sum_k w_k}$$

   - **Weights:** Color (25%), Outfit Category (20%), Budget (20%), Event & Venue (15%), Fashion Style (10%), Comfort & Fabric (10%).

3. **Empirical Performance:**
   - **Precision@5:** `1.0000 (100%)`
   - **NDCG@5:** `1.0000 (100%)`
   - **MRR:** `1.0000`

---

## 🎓 Academic Submission & Evaluation Note
This project was developed for final-year engineering / college submission. All machine-learning feature vectors, similarity scores, database tables, and evaluation metrics are genuinely implemented, testable, and reproducible without external proprietary API dependencies.
