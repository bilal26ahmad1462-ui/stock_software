from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Create Database
def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('''
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        price REAL,
        quantity INTEGER
    )
    ''')
    conn.close()

init_db()

# LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        if user == "admin" and pwd == "1234":
            session['user'] = user
            return redirect('/')
        else:
            return "Invalid Login"

    return render_template('login.html')

# LOGOUT
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

# HOME
@app.route('/')
def index():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    products = conn.execute('SELECT * FROM products').fetchall()
    conn.close()

    return render_template('index.html', products=products)

# ADD PRODUCT
@app.route('/add', methods=['GET', 'POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':
        name = request.form['name']
        price = float(request.form['price'])
        quantity = int(request.form['quantity'])

        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
                     (name, price, quantity))
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add.html')

# DELETE PRODUCT
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM products WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

# SELL PRODUCT
@app.route('/sell/<int:id>', methods=['GET', 'POST'])
def sell(id):
    conn = sqlite3.connect('database.db')
    product = conn.execute('SELECT * FROM products WHERE id=?', (id,)).fetchone()

    if request.method == 'POST':
        qty = int(request.form['quantity'])

        if qty > product[3]:
            return "Not enough stock!"

        new_qty = product[3] - qty

        conn.execute('UPDATE products SET quantity=? WHERE id=?', (new_qty, id))
        conn.commit()
        conn.close()

        total = qty * product[2]

        return render_template('invoice.html', product=product, qty=qty, total=total)

    conn.close()
    return render_template('sell.html', product=product)

if __name__ == '__main__':
    import os
port = int(os.environ.get("PORT", 10000))
app.run(host='0.0.0.0', port=port)