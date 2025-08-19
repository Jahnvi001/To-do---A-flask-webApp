from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app import db
from app.models import Task

tasks_bp = Blueprint('tasks', __name__)

#show all tasks for all logged-in user 
@tasks_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    tasks = Task.query.filter_by(user_id=session['user_id']).all()
    return render_template('tasks.html', tasks=tasks)

#add new task
@tasks_bp.route('/add', methods=['POST', 'GET'])
def add_task():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    title = request.form.get('title')
    if title:
        new_task = Task(title=title, status="Pending", user_id=session['user_id'])
        db.session.add(new_task)
        db.session.commit()
        flash('Task added successfully.', 'success')

    return redirect(url_for('tasks.dashboard'))


@tasks_bp.route('/toggle/<int:task_id>', methods=['POST'])
def toggle_status(task_id):
    task = Task.query.get(task_id)
    if task:
        if task.status == 'Pending':
            task.status = 'Working' 
        elif task.status == 'Working':
            task.status = 'Done'
        else:
            task.status = 'Pending'
        db.session.commit()
    return redirect(url_for('tasks.dashboard'))

@tasks_bp.route('/delete/<int:task_id>', methods=['POST'])
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    if task.user_id != session.get('user_id'):
        return "Unauthorized", 403

    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('tasks.dashboard')) 