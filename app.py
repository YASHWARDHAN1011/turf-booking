from flask import redirect
from flask import render_template
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

# ---------- DATABASE SETUP ----------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            slot TEXT NOT NULL,
            name TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------- TIME SLOTS ----------
SLOTS = [
    "06:00-07:00",
    "07:00-08:00",
    "08:00-09:00",
    "09:00-10:00",
    "17:00-18:00",
    "18:00-19:00",
    "19:00-20:00",
    "20:00-21:00",
    "21:00-22:00"
]

# ---------- ROUTES ----------
@app.route("/")
def home():
    return "Turf Booking Backend Running"

# View available slots for a date
@app.route("/slots/<date>")
def get_slots(date):
    conn = get_db_connection()

    booked = conn.execute(
        "SELECT slot FROM bookings WHERE date = ?",
        (date,)
    ).fetchall()

    conn.close()

    booked_slots = [b["slot"] for b in booked]

    all_slots = [
        "06:00-07:00",
        "07:00-08:00",
        "09:00-10:00",
        "17:00-18:00",
        "18:00-19:00",
        "19:00-20:00",
        "20:00-21:00"
    ]

    available = [s for s in all_slots if s not in booked_slots]

    return jsonify({ "slots": available })

# Book a slot
@app.route("/book", methods=["POST"])
def book_slot():
    data = request.json
    date = data["date"]
    slot = data["slot"]
    name = data["name"]

    conn = get_db_connection()

    # Check if already booked
    existing = conn.execute(
        "SELECT * FROM bookings WHERE date = ? AND slot = ?",
        (date, slot)
    ).fetchone()

    if existing:
        conn.close()
        return jsonify({"message": "Slot already booked"}), 400

    conn.execute(
        "INSERT INTO bookings (date, slot, name) VALUES (?, ?, ?)",
        (date, slot, name)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Booking successful"})
    
@app.route("/ui")
def ui():
    return render_template("index.html")

@app.route("/admin")
def admin():
    date = request.args.get("date")  # read ?date=YYYY-MM-DD

    conn = get_db_connection()

    if date:
        bookings = conn.execute(
            "SELECT id, date, slot, name FROM bookings WHERE date = ? ORDER BY slot",
            (date,)
        ).fetchall()
    else:
        bookings = conn.execute(
            "SELECT id, date, slot, name FROM bookings ORDER BY date",
        ).fetchall()

    conn.close()
    return render_template("admin.html", bookings=bookings, selected_date=date)

@app.route("/delete/<int:booking_id>", methods=["POST"])
def delete_booking(booking_id):
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM bookings WHERE id = ?",
        (booking_id,)
    )
    conn.commit()
    conn.close()

    return redirect("/admin")



if __name__ == "__main__":
    app.run(debug=True)
