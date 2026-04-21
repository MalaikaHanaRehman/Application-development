from flask import Flask, render_template, request, redirect, url_for
from config import Config
from models import db, User, Employee, LeaveRequest
from flask_login import LoginManager, login_user, logout_user, login_required, current_user

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# here's database
with app.app_context():
    db.create_all()

    # create the default admin user (IT'S VERY IMP)
    if not User.query.first():
        admin = User(username="admin", password="admin")
        db.session.add(admin)
        db.session.commit()

# the authentication

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/')

# there's the dashboard

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

# oh, the employees

@app.route('/employees')
@login_required
def employees():
    all_emp = Employee.query.all()
    return render_template('employees.html', employees=all_emp)

@app.route('/add_employee', methods=['GET', 'POST'])
@login_required
def add_employee():
    if request.method == 'POST':
        new_emp = Employee(
            name=request.form['name'],
            role=request.form['role'],
            salary=request.form['salary']
        )
        db.session.add(new_emp)
        db.session.commit()
        return redirect('/employees')
    return render_template('add_employee.html')

# the leaves

@app.route('/apply_leave', methods=['POST'])
@login_required
def apply_leave():
    leave = LeaveRequest(
        employee_name=current_user.username,
        reason=request.form['reason']
    )
    db.session.add(leave)
    db.session.commit()
    return redirect('/dashboard')

if __name__ == '__main__':
    app.run(debug=True)