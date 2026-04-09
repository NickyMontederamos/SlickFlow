from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, Response
from database.db import init_db, get_db_connection
from datetime import datetime
import csv, io
from functools import wraps

app = Flask(__name__)
app.secret_key = 'slickflow-secret-2026'

@app.context_processor
def inject_now():
    return {'now': datetime.now().strftime('%B %d, %Y'), 'now_date': datetime.now().strftime('%Y-%m-%d')}

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get('role') not in roles:
                flash('Access denied.', 'error')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated
    return decorator

@app.route('/')
def index():
    return redirect(url_for('dashboard') if 'user_id' in session else url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username=? AND password=?',
            (request.form['username'], request.form['password'])).fetchone()
        conn.close()
        if user:
            session.update({'user_id': user['id'], 'username': user['username'],
                'role': user['role'], 'full_name': user['full_name']})
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    uid, role = session['user_id'], session['role']
    today = datetime.now().strftime('%Y-%m-%d')
    is_admin = role == 'admin'
    where = '' if is_admin else f'WHERE t.assigned_to={uid}'
    total_workflows = conn.execute('SELECT COUNT(*) FROM workflows' + ('' if is_admin else f' WHERE created_by={uid}')).fetchone()[0]
    total_tasks = conn.execute(f'SELECT COUNT(*) FROM tasks' + ('' if is_admin else f' WHERE assigned_to={uid}')).fetchone()[0]
    open_tasks = conn.execute(f"SELECT COUNT(*) FROM tasks WHERE status='Open'" + ('' if is_admin else f' AND assigned_to={uid}')).fetchone()[0]
    done_tasks = conn.execute(f"SELECT COUNT(*) FROM tasks WHERE status='Done'" + ('' if is_admin else f' AND assigned_to={uid}')).fetchone()[0]
    overdue = conn.execute(f"SELECT COUNT(*) FROM tasks WHERE due_date < '{today}' AND status != 'Done'" + ('' if is_admin else f' AND assigned_to={uid}')).fetchone()[0]
    recent_tasks = conn.execute(f'SELECT t.*, u.full_name as assignee_name, w.title as workflow_title FROM tasks t JOIN users u ON t.assigned_to=u.id JOIN workflows w ON t.workflow_id=w.id {where} ORDER BY t.created_at DESC LIMIT 8').fetchall()
    users_count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0] if is_admin else 0
    conn.close()
    return render_template('dashboard.html', total_workflows=total_workflows, total_tasks=total_tasks,
        open_tasks=open_tasks, done_tasks=done_tasks, overdue=overdue,
        recent_tasks=recent_tasks, users_count=users_count)

@app.route('/workflows')
@login_required
def workflows():
    conn = get_db_connection()
    uid, role = session['user_id'], session['role']
    q = 'SELECT w.*, u.full_name as creator FROM workflows w JOIN users u ON w.created_by=u.id'
    wfs = conn.execute(q if role=='admin' else q+f' WHERE w.created_by={uid}').fetchall()
    conn.close()
    return render_template('workflows.html', workflows=wfs)

@app.route('/workflows/new', methods=['GET', 'POST'])
@login_required
def new_workflow():
    if request.method == 'POST':
        conn = get_db_connection()
        conn.execute('INSERT INTO workflows (title,description,priority,status,created_by,created_at) VALUES (?,?,?,?,?,?)',
            (request.form['title'], request.form['description'], request.form['priority'],
             'Active', session['user_id'], datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit(); conn.close()
        flash('Workflow created!', 'success')
        return redirect(url_for('workflows'))
    return render_template('new_workflow.html')

@app.route('/workflows/<int:wid>')
@login_required
def view_workflow(wid):
    conn = get_db_connection()
    wf = conn.execute('SELECT w.*, u.full_name as creator FROM workflows w JOIN users u ON w.created_by=u.id WHERE w.id=?', (wid,)).fetchone()
    task_list = conn.execute('SELECT t.*, u.full_name as assignee FROM tasks t JOIN users u ON t.assigned_to=u.id WHERE t.workflow_id=? ORDER BY t.due_date', (wid,)).fetchall()
    user_list = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return render_template('view_workflow.html', workflow=wf, tasks=task_list, users=user_list)

@app.route('/tasks')
@login_required
def tasks():
    conn = get_db_connection()
    uid, role = session['user_id'], session['role']
    q = 'SELECT t.*, u.full_name as assignee, w.title as workflow FROM tasks t JOIN users u ON t.assigned_to=u.id JOIN workflows w ON t.workflow_id=w.id'
    all_tasks = conn.execute(q if role=='admin' else q+f' WHERE t.assigned_to={uid}').fetchall()
    conn.close()
    return render_template('tasks.html', tasks=all_tasks)

@app.route('/tasks/new', methods=['POST'])
@login_required
def new_task():
    wid = request.form['workflow_id']
    conn = get_db_connection()
    conn.execute('INSERT INTO tasks (title,assigned_to,due_date,priority,status,workflow_id,notes,created_at) VALUES (?,?,?,?,?,?,?,?)',
        (request.form['title'], request.form['assigned_to'], request.form['due_date'],
         request.form['priority'], 'Open', wid, request.form.get('notes',''), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    conn.commit(); conn.close()
    flash('Task added!', 'success')
    return redirect(url_for('view_workflow', wid=wid))

@app.route('/tasks/<int:tid>/update', methods=['POST'])
@login_required
def update_task(tid):
    conn = get_db_connection()
    task = conn.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    conn.execute('UPDATE tasks SET status=? WHERE id=?', (request.form['status'], tid))
    conn.commit(); conn.close()
    flash('Task updated!', 'success')
    return redirect(url_for('view_workflow', wid=task['workflow_id']))

@app.route('/users')
@login_required
@role_required('admin')
def users():
    conn = get_db_connection()
    all_users = conn.execute('SELECT * FROM users ORDER BY full_name').fetchall()
    conn.close()
    return render_template('users.html', users=all_users)

@app.route('/users/new', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def new_user():
    if request.method == 'POST':
        conn = get_db_connection()
        conn.execute('INSERT INTO users (full_name,username,password,role,email) VALUES (?,?,?,?,?)',
            (request.form['full_name'], request.form['username'], request.form['password'],
             request.form['role'], request.form['email']))
        conn.commit(); conn.close()
        flash('User created!', 'success')
        return redirect(url_for('users'))
    return render_template('new_user.html')

@app.route('/reports')
@login_required
def reports():
    conn = get_db_connection()
    by_status = conn.execute("SELECT status, COUNT(*) as count FROM tasks GROUP BY status").fetchall()
    by_priority = conn.execute("SELECT priority, COUNT(*) as count FROM tasks GROUP BY priority").fetchall()
    by_workflow = conn.execute("SELECT w.title, COUNT(t.id) as count FROM workflows w LEFT JOIN tasks t ON w.id=t.workflow_id GROUP BY w.id").fetchall()
    conn.close()
    return render_template('reports.html', by_status=by_status, by_priority=by_priority, by_workflow=by_workflow)

@app.route('/reports/export')
@login_required
def export_csv():
    conn = get_db_connection()
    task_list = conn.execute('SELECT t.title, t.status, t.priority, t.due_date, u.full_name as assignee, w.title as workflow FROM tasks t JOIN users u ON t.assigned_to=u.id JOIN workflows w ON t.workflow_id=w.id').fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Task','Status','Priority','Due Date','Assignee','Workflow'])
    for t in task_list:
        writer.writerow([t['title'], t['status'], t['priority'], t['due_date'], t['assignee'], t['workflow']])
    output.seek(0)
    return Response(output, mimetype='text/csv', headers={'Content-Disposition': 'attachment;filename=slickflow_report.csv'})

@app.route('/api/tasks')
def api_tasks():
    conn = get_db_connection()
    result = conn.execute('SELECT t.id, t.title, t.status, t.priority, t.due_date, u.full_name as assignee FROM tasks t JOIN users u ON t.assigned_to=u.id').fetchall()
    conn.close()
    return jsonify([dict(r) for r in result])

@app.route('/api/workflows')
def api_workflows():
    conn = get_db_connection()
    result = conn.execute('SELECT * FROM workflows').fetchall()
    conn.close()
    return jsonify([dict(r) for r in result])

@app.route('/api/stats')
def api_stats():
    conn = get_db_connection()
    today = datetime.now().strftime('%Y-%m-%d')
    stats = {
        'total_tasks': conn.execute('SELECT COUNT(*) FROM tasks').fetchone()[0],
        'open': conn.execute("SELECT COUNT(*) FROM tasks WHERE status='Open'").fetchone()[0],
        'in_progress': conn.execute("SELECT COUNT(*) FROM tasks WHERE status='In Progress'").fetchone()[0],
        'done': conn.execute("SELECT COUNT(*) FROM tasks WHERE status='Done'").fetchone()[0],
        'overdue': conn.execute(f"SELECT COUNT(*) FROM tasks WHERE due_date < '{today}' AND status != 'Done'").fetchone()[0],
    }
    conn.close()
    return jsonify(stats)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
