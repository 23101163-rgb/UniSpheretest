# UniLink - UAP CSE Department Platform

## Setup Instructions for PyCharm

### Step 1: Install Python
- Download Python 3.11+ from https://www.python.org/downloads/
- During installation, CHECK "Add Python to PATH"

### Step 2: Open Project in PyCharm
1. Open PyCharm
2. Click **File → Open** and select the `unilink_project` folder
3. PyCharm will detect it as a Django project

### Step 3: Create Virtual Environment
1. Go to **File → Settings → Project → Python Interpreter**
2. Click the gear icon → **Add → Virtual Environment → New**
3. Select Python 3.11+ as base interpreter → Click OK

Or via terminal (in PyCharm's Terminal tab):
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### Step 4: Install Dependencies
In PyCharm's terminal:
```bash
pip install -r requirements.txt
```

### Step 5: Run Migrations
```bash
python manage.py makemigrations accounts materials thesis forum jobs complaints events notifications
python manage.py migrate
```

### Step 6: Create Superuser (Admin)
```bash
python manage.py createsuperuser
```
- Username: admin
- Email: admin@uap-bd.edu
- Password: (your choice)
- Then go to http://127.0.0.1:8000/admin/ and set this user's role to "admin" and university_id to "ADMIN001"

### Step 7: Create Forum Categories
In Django Admin (http://127.0.0.1:8000/admin/), go to Forum → Categories and add:
- Academic Discussion (slug: academic-discussion)
- Project Help (slug: project-help)
- Coding Problems (slug: coding-problems)
- Research Queries (slug: research-queries)
- Career Advice (slug: career-advice)
- General (slug: general)

### Step 8: Run the Server
```bash
python manage.py runserver
```
Visit: http://127.0.0.1:8000/

### Step 9: Configure PyCharm Django Support (Optional but Recommended)
1. Go to **File → Settings → Languages & Frameworks → Django**
2. Check "Enable Django Support"
3. Set Django project root: (your project folder)
4. Set Settings: `unilink/settings.py`
5. Set Manage script: `manage.py`

Now you can run the server using PyCharm's green Run button!

---

## Project Structure
```
unilink_project/
├── manage.py
├── requirements.txt
├── unilink/              # Main project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/             # User auth, roles, profiles
├── materials/            # Study material CRUD + ratings
├── thesis/               # Thesis archive, mentors, research groups
├── forum/                # Discussion threads, replies, upvotes
├── jobs/                 # Job/internship portal + bookmarks
├── complaints/           # Anonymous complaints + tracking
├── events/               # Event management + registration
├── notifications/        # Notification system
├── templates/            # All HTML templates (Bootstrap 5)
├── static/               # CSS, JS, images
└── media/                # User uploads (auto-created)
```

## User Roles
- **Student**: Browse materials, join groups, apply to jobs, submit complaints
- **Teacher**: Upload materials, create events, mentor thesis groups
- **Alumni**: Share jobs, mentor students, join discussions
- **Admin**: Manage users, moderate content, handle complaints

## What's Left to Complete
The core backend (models, views, URLs, forms) is fully built. Some templates
are placeholder stubs marked "Under Construction". You need to:
1. Complete the placeholder templates (jobs detail, complaints, events, notifications)
   by copying the pattern from the completed templates
2. Add more styling in static/css/style.css if desired
3. Add email verification logic (FR-18) if needed
4. Add password reset views (FR-19) - Django has built-in views for this
