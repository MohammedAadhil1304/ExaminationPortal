from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from config import Config
from models import db, User, Exam, Question, Result
from werkzeug.security import generate_password_hash, check_password_hash
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Create database tables and initial admin user
with app.app_context():
    db.create_all()
    if not User.query.filter_by(role='admin').first():
        admin = User(
            email='admin@example.com',
            name='Admin User',
            password=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: email=admin@example.com, name=Admin User, password=admin123")

# Helper to check if user is logged in and has the required role
def login_required(role=None):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in first.')
                return redirect(url_for('login'))
            if role and session['role'] != role:
                flash(f'Unauthorized access. {role.capitalize()} privileges required.')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator

# Context processor to make theme available to all templates
@app.context_processor
def inject_theme():
    theme = session.get('theme', 'light')  # Default to light mode
    return dict(theme=theme)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        name = request.form['name']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered.')
            return redirect(url_for('register'))
        user = User(email=email, name=name, password=generate_password_hash(password), role='user')
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['role'] = user.role
            flash(f'Logged in as {user.role}.')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials.')
    return render_template('login.html')

@app.route('/dashboard')
@login_required()
def dashboard():
    if session['role'] == 'admin':
        results = Result.query.all()
        result_data = [
            {
                'user_id': result.user_id,
                'user_name': User.query.get(result.user_id).name,
                'user_email': User.query.get(result.user_id).email,
                'exam_name': Exam.query.get(result.exam_id).name,
                'score': result.score,
                'id': result.id
            } for result in results
        ]
        admin_exams = Exam.query.filter_by(created_by=session['user_id']).all()
        exam_data = [
            {
                'id': exam.id,
                'name': exam.name,
                'attempts_allowed': exam.attempts_allowed,
                'num_questions': exam.num_questions,
                'status': exam.status
            } for exam in admin_exams
        ]
        return render_template('dashboard.html', results=result_data, exams=exam_data, role=session['role'])
    else:
        exams = Exam.query.all()
        user_results = Result.query.filter_by(user_id=session['user_id']).all()
        exam_data = [
            {
                'id': exam.id,
                'name': exam.name,
                'remaining_attempts': exam.attempts_allowed - Result.query.filter_by(user_id=session['user_id'], exam_id=exam.id).count()
            } for exam in exams
        ]
        user_result_data = [
            {
                'exam_name': Exam.query.get(result.exam_id).name,
                'score': result.score,
                'id': result.id
            } for result in user_results
        ]
        return render_template('dashboard.html', exams=exam_data, user_results=user_result_data, role=session['role'])

@app.route('/create_exam', methods=['GET', 'POST'])
@login_required('admin')
def create_exam():
    if request.method == 'POST':
        print("POST request received in /create_exam")  # Debug
        if 'confirm' in request.form:
            print("Confirmation step triggered")  # Debug
            name = request.form['name']
            attempts_allowed = int(request.form['attempts_allowed'])
            num_questions = int(request.form['num_questions'])
            exam = Exam(name=name, attempts_allowed=attempts_allowed, num_questions=num_questions, 
                        created_by=session['user_id'], status='Pending')
            db.session.add(exam)
            db.session.commit()
            flash('Exam created. Now add the required questions.')
            print(f"Redirecting to add_question for exam_id={exam.id}")  # Debug
            return redirect(url_for('add_question', exam_id=exam.id))
        else:
            print("Showing confirmation step")  # Debug
            name = request.form['name']
            attempts_allowed = request.form['attempts_allowed']
            num_questions = request.form['num_questions']
            return render_template('create_exam.html', confirm=True, name=name, attempts_allowed=attempts_allowed, num_questions=num_questions)
    print("GET request: Rendering create_exam.html")  # Debug
    return render_template('create_exam.html', confirm=False)

@app.route('/add_question/<int:exam_id>', methods=['GET', 'POST'])
@login_required('admin')
def add_question(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.created_by != session['user_id']:
        flash('You can only add questions to your own exams.')
        return redirect(url_for('dashboard'))
    questions_added = Question.query.filter_by(exam_id=exam_id).count()
    if request.method == 'POST':
        if questions_added >= exam.num_questions:
            flash('You have already added the required number of questions.')
            return redirect(url_for('add_question', exam_id=exam_id))
        text = request.form['text']
        option_a = request.form['option_a']
        option_b = request.form['option_b']
        option_c = request.form['option_c']
        option_d = request.form['option_d']
        correct_answer = request.form['correct_answer']
        question = Question(exam_id=exam_id, text=text, option_a=option_a, option_b=option_b,
                            option_c=option_c, option_d=option_d, correct_answer=correct_answer)
        db.session.add(question)
        db.session.commit()
        flash('Question added successfully.')
        questions_added += 1
        if questions_added == exam.num_questions:
            flash('All questions added. Please confirm the exam.')
        return redirect(url_for('add_question', exam_id=exam_id))
    return render_template('add_question.html', exam_id=exam_id, exam=exam, questions_added=questions_added)

@app.route('/confirm_exam/<int:exam_id>', methods=['POST'])
@login_required('admin')
def confirm_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.created_by != session['user_id']:
        flash('You can only confirm your own exams.')
        return redirect(url_for('dashboard'))
    questions_added = Question.query.filter_by(exam_id=exam_id).count()
    if questions_added != exam.num_questions:
        flash(f'You must add exactly {exam.num_questions} questions before confirming. Currently added: {questions_added}.')
        return redirect(url_for('add_question', exam_id=exam_id))
    exam.status = 'Completed'
    db.session.commit()
    flash('Exam confirmed successfully.')
    return redirect(url_for('dashboard'))

@app.route('/exam_list')
@login_required('user')
def exam_list():
    exams = Exam.query.filter_by(status='Completed').all()
    exam_data = [
        {
            'id': exam.id,
            'name': exam.name,
            'remaining_attempts': exam.attempts_allowed - Result.query.filter_by(user_id=session['user_id'], exam_id=exam.id).count()
        } for exam in exams
    ]
    return render_template('exam_list.html', exams=exam_data)

@app.route('/take_exam/<int:exam_id>', methods=['GET', 'POST'])
@login_required('user')
def take_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.status != 'Completed':
        flash('This exam is not yet available.')
        return redirect(url_for('dashboard'))
    questions = Question.query.filter_by(exam_id=exam_id).all()
    user_attempts = Result.query.filter_by(user_id=session['user_id'], exam_id=exam_id).count()
    if user_attempts >= exam.attempts_allowed:
        flash(f'You have exceeded the allowed attempts ({exam.attempts_allowed}) for this exam.')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        score = 0
        for question in questions:
            user_answer = request.form.get(f'question_{question.id}')
            if user_answer == question.correct_answer:
                score += 1
        result = Result(user_id=session['user_id'], exam_id=exam_id, score=score, attempts_taken=user_attempts + 1)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('take_exam.html', exam=exam, questions=questions)

@app.route('/result/<int:result_id>')
@login_required()
def result(result_id):
    result = Result.query.get_or_404(result_id)
    if result.user_id != session['user_id'] and session['role'] != 'admin':
        flash('You can only view your own results.')
        return redirect(url_for('dashboard'))
    exam = Exam.query.get(result.exam_id)
    pdf_file = f"static/result_{result_id}.pdf"
    c = canvas.Canvas(pdf_file, pagesize=letter)
    c.drawString(100, 750, f"Exam: {exam.name}")
    c.drawString(100, 730, f"Score: {result.score}")
    c.save()
    return render_template('result.html', result=result, exam=exam, pdf_file=pdf_file)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('role', None)
    flash('Logged out successfully.')
    return redirect(url_for('index'))

@app.route('/set_theme', methods=['POST'])
def set_theme():
    theme = request.json.get('theme')
    if theme in ['light', 'dark']:
        session['theme'] = theme
        return jsonify({'status': 'success'})
    return jsonify({'status': 'error', 'message': 'Invalid theme'})

if __name__ == '__main__':
    app.run(debug=True)