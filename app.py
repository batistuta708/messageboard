from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL
import config

app = Flask(__name__)
app.config.from_object(config)

mysql = MySQL(app)

@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, subject FROM messages WHERE parent_id IS NULL ORDER BY created_at DESC")
    threads = cur.fetchall()
    cur.close()
    return render_template('index.html', threads=threads)

@app.route('/thread/<int:thread_id>')
def thread(thread_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM messages WHERE id = %s", (thread_id,))
    root = cur.fetchone()

    cur.execute("SELECT * FROM messages WHERE parent_id = %s ORDER BY created_at ASC", (thread_id,))
    replies = cur.fetchall()

    cur.close()
    return render_template('thread.html', root=root, replies=replies)

@app.route('/post', methods=['GET', 'POST'])
def post():
    if request.method == 'POST':
        subject = request.form['subject']
        body = request.form['body']
        author = request.form['author']
        parent_id = request.form.get('parent_id') or None

        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO messages (subject, body, author, parent_id) VALUES (%s, %s, %s, %s)",
                    (subject, body, author, parent_id))
        mysql.connection.commit()
        cur.close()

        return redirect(url_for('index') if not parent_id else url_for('thread', thread_id=parent_id))
    else:
        parent_id = request.args.get('parent_id')
        return render_template('post_form.html', parent_id=parent_id)
