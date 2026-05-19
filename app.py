from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = 'secret123'


# KONEK DATABASE MYSQL
def get_db():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="rpl-app"
    )
    return conn

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('register.html')

# ================= LOGIN =================
@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        user = request.form['username']
        pw = request.form['password']

        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (user, pw)
        )

        data = cursor.fetchone()

        cursor.close()
        conn.close()

        if data:
            session['user_id'] = data['id']
            return redirect('/dashboard')

    return render_template('login.html')


# ================= DASHBOARD =================
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    # semua task
    cursor.execute(
        "SELECT * FROM todos WHERE user_id=%s",
        (session['user_id'],)
    )

    todos = cursor.fetchall()

    # total task
    total_tasks = len(todos)

    # completed task
    completed_tasks = 0

    for t in todos:
        if t['status'] == 'Completed':
            completed_tasks += 1

    # hitung progress %
    if total_tasks > 0:
        progress = int((completed_tasks / total_tasks) * 100)
    else:
        progress = 0

    cursor.close()
    conn.close()

    return render_template(
        'dashboard.html',
        todos=todos,
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        progress=progress
    )

@app.route('/tasks')
def tasks():

    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()

    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM todos WHERE user_id=%s",
        (session['user_id'],)
    )

    todos = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'tasks.html',
        todos=todos
    )
# ================= PROFILE =================
@app.route('/profile')
def profile():

    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE id=%s",
        (session['user_id'],)
    )

    user = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('profile.html', user=user)

# ================= ADD TODO =================
@app.route('/add', methods=['POST'])
def add():

    if 'user_id' not in session:
        return redirect('/')

    task = request.form['task']

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO todos (task, user_id, status) VALUES (%s, %s, %s)",
       (task, session['user_id'], 'Pending')
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/dashboard')


# ================= DELETE TODO =================
@app.route('/delete/<int:id>')
def delete(id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM todos WHERE id=%s",
        (id,)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/dashboard')

# ================= COMPLETE TASK =================
@app.route('/complete/<int:id>')
def complete(id):

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE todos SET status=%s WHERE id=%s",
        ('Completed', id)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return redirect('/dashboard')

# ================= EDIT TODO =================
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':

        task = request.form['task']

        cursor.execute(
            "UPDATE todos SET task=%s WHERE id=%s",
            (task, id)
        )

        conn.commit()

        cursor.close()
        conn.close()

        return redirect('/dashboard')

    cursor.execute(
        "SELECT * FROM todos WHERE id=%s",
        (id,)
    )

    todo = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('edit.html', todo=todo)


# ================= LOGOUT =================
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# ================= RUN APP =================
if __name__ == '__main__':
    app.run(debug=True)
    