# 📝 Online Examination System

A full-featured web-based examination platform built with **Flask** and **SQLite**. It supports two roles — **Admin** and **User** — enabling admins to create and manage exams while users can take them and download their results as PDFs.

---

## ✨ Features

### 👤 User Roles
| Role  | Capabilities |
|-------|-------------|
| **Admin** | Create exams, add questions, confirm/publish exams, view all results |
| **User**  | Register, browse available exams, take exams, view personal results |

### 🔑 Authentication
- Secure registration and login with **password hashing** (Werkzeug)
- Session-based authentication with role enforcement
- A default admin account is created automatically on first run

### 📋 Exam Management (Admin)
- Create exams with a configurable name, number of questions, and allowed attempts
- Add multiple-choice questions (4 options: A, B, C, D) with a designated correct answer
- Two-step exam creation with a confirmation step before publishing
- Exams have a **Pending** status until all questions are added and confirmed (**Completed**)

### 📝 Exam Taking (User)
- Browse all published (Completed) exams
- Attempt tracking — users cannot exceed the allowed number of attempts per exam
- Automatic score calculation upon submission

### 📄 Results & PDF Export
- Instant score display after exam submission
- Results are automatically exported as a **PDF** (via ReportLab) and stored in `static/`
- Admins can view all users' results; users can only view their own

### 🌗 Dark / Light Theme
- Toggle between dark and light mode via a button in the navigation bar
- Theme preference is stored in the user session

---

## 🗂️ Project Structure

```
online_exam_system/
├── app.py              # Main Flask application — routes and business logic
├── config.py           # App configuration (database URI, secret key)
├── models.py           # SQLAlchemy database models
├── requirements.txt    # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css   # Application styles (light/dark theme)
│   └── js/
│       └── script.js   # Client-side JS (theme toggle)
└── templates/
    ├── base.html        # Base layout with navigation and flash messages
    ├── index.html       # Landing / home page
    ├── login.html       # Login form
    ├── register.html    # Registration form
    ├── dashboard.html   # Role-specific dashboard
    ├── create_exam.html # Exam creation form (admin)
    ├── add_question.html# Question entry form (admin)
    ├── exam_list.html   # List of available exams (user)
    ├── take_exam.html   # Exam-taking interface (user)
    └── result.html      # Result display with PDF download link
```

---

## 🗃️ Database Models

### `User`
| Column     | Type    | Description                        |
|------------|---------|------------------------------------|
| `id`       | Integer | Primary key                        |
| `email`    | String  | Unique email address               |
| `name`     | String  | Display name                       |
| `password` | String  | Hashed password                    |
| `role`     | String  | `'admin'` or `'user'` (default)    |

### `Exam`
| Column             | Type    | Description                              |
|--------------------|---------|------------------------------------------|
| `id`               | Integer | Primary key                              |
| `name`             | String  | Exam title                               |
| `attempts_allowed` | Integer | Max attempts per user                    |
| `num_questions`    | Integer | Total questions required                 |
| `status`           | String  | `'Pending'` or `'Completed'`             |
| `created_by`       | Integer | Foreign key → `User.id`                  |

### `Question`
| Column           | Type    | Description                  |
|------------------|---------|------------------------------|
| `id`             | Integer | Primary key                  |
| `exam_id`        | Integer | Foreign key → `Exam.id`      |
| `text`           | String  | Question text                |
| `option_a/b/c/d` | String  | Answer choices               |
| `correct_answer` | String  | The correct option value     |

### `Result`
| Column           | Type    | Description                  |
|------------------|---------|------------------------------|
| `id`             | Integer | Primary key                  |
| `user_id`        | Integer | Foreign key → `User.id`      |
| `exam_id`        | Integer | Foreign key → `Exam.id`      |
| `score`          | Integer | Number of correct answers    |
| `attempts_taken` | Integer | Which attempt this was       |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/online_exam_system.git
cd online_exam_system
```

### 2. Create and Activate a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Application

Open `config.py` and replace the placeholder secret key with a strong random string:

```python
SECRET_KEY = 'replace-this-with-a-secure-random-key'
```

### 5. Run the Application

```bash
python app.py
```

The app will start at **http://127.0.0.1:5000**.

> On first launch, the SQLite database (`exam.db`) is created automatically and a default admin account is seeded.

---

## 🔐 Default Admin Credentials

| Field    | Value               |
|----------|---------------------|
| Email    | `admin@example.com` |
| Password | `admin123`          |

> ⚠️ **Change these credentials immediately in a production environment.**

---

## 🔄 Application Routes

| Method | Route                        | Access  | Description                         |
|--------|------------------------------|---------|-------------------------------------|
| GET    | `/`                          | Public  | Home / landing page                 |
| GET/POST | `/register`                | Public  | User registration                   |
| GET/POST | `/login`                   | Public  | User login                          |
| GET    | `/logout`                    | Auth    | Logout and clear session            |
| GET    | `/dashboard`                 | Auth    | Role-specific dashboard             |
| GET/POST | `/create_exam`             | Admin   | Create a new exam                   |
| GET/POST | `/add_question/<exam_id>`  | Admin   | Add questions to an exam            |
| POST   | `/confirm_exam/<exam_id>`    | Admin   | Publish exam (set status=Completed) |
| GET    | `/exam_list`                 | User    | Browse available exams              |
| GET/POST | `/take_exam/<exam_id>`     | User    | Take an exam and submit answers     |
| GET    | `/result/<result_id>`        | Auth    | View exam result and download PDF   |
| POST   | `/set_theme`                 | Auth    | Toggle dark/light theme (JSON API)  |

---

## 🛠️ Tech Stack

| Layer      | Technology                     |
|------------|-------------------------------|
| Backend    | Python, Flask                 |
| Database   | SQLite via Flask-SQLAlchemy   |
| Auth       | Werkzeug password hashing     |
| PDF Export | ReportLab                     |
| Frontend   | HTML5, CSS3, Vanilla JS       |
| Fonts      | Google Fonts (Roboto)         |

---

## 📦 Dependencies

```
Flask==2.3.3
Flask-SQLAlchemy==3.0.3
Werkzeug==2.3.7
reportlab==4.0.4
```

Install all with:
```bash
pip install -r requirements.txt
```

---

## 🔒 Security Notes

- All passwords are stored as **bcrypt-compatible hashes** using Werkzeug's `generate_password_hash`.
- Role-based access is enforced on every protected route via the `login_required` decorator.
- The `SECRET_KEY` in `config.py` must be changed to a long, random value before deploying.
- PDF result files are stored in `static/` — consider restricting direct access in production via your web server configuration.

---

## 📸 User Flow

```
[Landing Page]
      │
      ├─► [Register] ──► [Login]
      │                     │
      │              ┌──────┴──────┐
      │           [Admin]       [User]
      │              │              │
      │       [Dashboard]    [Dashboard]
      │              │              │
      │       [Create Exam]  [Exam List]
      │              │              │
      │       [Add Questions] [Take Exam]
      │              │              │
      │       [Confirm Exam]  [View Result]
      │                            │
      └────────────────────────────┘
                  [PDF Download]
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes: `git commit -m 'Add your feature'`
4. Push to the branch: `git push origin feature/your-feature`
5. Open a Pull Request

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
