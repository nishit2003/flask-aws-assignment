import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, send_from_directory

app = Flask(__name__)
# Explicit paths are better for Apache/WSGI environments
BASE_DIR = '/home/ubuntu/flaskapp'
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'uploads')
DATABASE = os.path.join(BASE_DIR, 'database.db')

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']
    firstname = request.form['firstname']
    lastname = request.form['lastname']
    email = request.form['email']
    address = request.form['address']
    
    # Handle File Upload
    file = request.files.get('file')
    word_count = 0
    filename = ""
    
    if file and file.filename != '':
        filename = file.filename
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Word count logic
        with open(file_path, 'r') as f:
            content = f.read()
            word_count = len(content.split())

    # Save to SQLite
    db = get_db()
    db.execute('''INSERT INTO users (username, password, firstname, lastname, email, address, filename, word_count) 
                  VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', 
               (username, password, firstname, lastname, email, address, filename, word_count))
    db.commit()
    db.close()
    
    return redirect('/flaskapp/profile/'+ str(username))

@app.route('/profile/<username>')
def profile(username):
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    db.close()
    return render_template('profile.html', user=user)

# Route for the download button
@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        # Query the DB for the user
        user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, password)).fetchone()
        db.close()
        
        if user:
            return redirect('/flaskapp/profile/' + str(username))
        else:
            return "<h1>Invalid Credentials</h1><a href='/login'>Try again</a>"
            
    return render_template('login.html')

if __name__ == '__main__':
    app.run(debug=True)
