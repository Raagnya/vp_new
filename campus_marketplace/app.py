from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"  # needed for flashing messages

# MySQL connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="raagnya",
    database="miniproj"
)

@app.route('/')
def index():
    return render_template('index.html')


# ---------- ACADEMICS ----------
@app.route('/academics')
def academics():
    return render_template('academics.html')


@app.route('/students')
def students():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    return render_template('students.html', students=students)


@app.route('/tutors')
def tutors():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tutor")
    tutors = cursor.fetchall()
    return render_template('tutors.html', tutors=tutors)


@app.route('/enroll', methods=['GET', 'POST'])
def enroll():
    if request.method == 'POST':
        srn = request.form['srn']
        semester = request.form['semester']
        courseid = request.form['courseid']

        cursor = db.cursor()
        try:
            cursor.execute(
                "INSERT INTO students (SRN, Semester, CourseID) VALUES (%s, %s, %s)",
                (srn, semester, courseid)
            )
            db.commit()
            flash("Student enrolled successfully!", "success")
        except mysql.connector.Error as err:
            flash(f"Error: {err}", "error")
        finally:
            cursor.close()

        return redirect(url_for('enroll'))

    return render_template('enroll.html')


# ---------- BUY & SELL ----------
@app.route('/items')
def items():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM item")
    items = cursor.fetchall()
    return render_template('items.html', items=items)

@app.route('/buy/<int:item_id>', methods=['POST'])
def buy(item_id):
    cursor = db.cursor()
    try:
        # Check current quantity and get price
        cursor.execute("SELECT Quantity, Price FROM item WHERE Item_ID = %s", (item_id,))
        result = cursor.fetchone()
        if result and result[0] > 0:
            quantity, price = result
            # Deduct quantity by 1
            cursor.execute("UPDATE item SET Quantity = Quantity - 1 WHERE Item_ID = %s", (item_id,))
            db.commit()
            
            # Add record to purchase_record
            cursor.execute(
                "INSERT INTO purchase_record (Item_ID, Amount_Paid) VALUES (%s, %s)",
                (item_id, price)
            )
            db.commit()
            
            flash("Item bought successfully!", "success")
        else:
            flash("Item is out of stock!", "error")
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "error")
    finally:
        cursor.close()
    
    return redirect(url_for('items'))


@app.route('/sell', methods=['GET', 'POST'])
def sell():
    if request.method == 'POST':
        item_name = request.form['item_name']
        item_condition = request.form['item_condition']
        quantity = request.form['quantity']
        price = request.form['price']

        cursor = db.cursor()

        # Generate next Item_ID
        cursor.execute("SELECT COALESCE(MAX(Item_ID), 0) + 1 FROM item")
        next_id = cursor.fetchone()[0]

        try:
            cursor.execute(
                "INSERT INTO item (Item_ID, Item_Name, Item_Condition, Quantity, Price) VALUES (%s, %s, %s, %s, %s)",
                (next_id, item_name, item_condition, quantity, price)
            )
            db.commit()
            flash("Item added successfully!", "success")
        except mysql.connector.Error as err:
            flash(f"Error: {err}", "error")
        finally:
            cursor.close()

        return redirect(url_for('items'))

    return render_template('sell.html')


@app.route('/purchases')
def purchases():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT Purchase_ID, Item_ID, Amount_Paid FROM purchase_record ORDER BY Purchase_ID DESC")
    records = cursor.fetchall()
    cursor.close()
    return render_template('purchases.html', records=records)


if __name__ == '__main__':
    app.run(debug=True)
