from flask import Flask, render_template, request, redirect, url_for, session
import os
import mysql.connector

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

DB = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", ""),
    "database": os.environ.get("DB_NAME", "MovieTicketDB"),
}

def get_db():
    return mysql.connector.connect(**DB)

# ── Step 1: Select Theatre ───────────────────────────────────────────────────
@app.route("/")
def step1():
    return render_template("step1.html")

# ── Step 2: Select Movie ─────────────────────────────────────────────────────
@app.route("/step2", methods=["POST"])
def step2():
    session["theatre"] = request.form["theatre"]
    session["city"]    = request.form["city"]
    return render_template("step2.html",
                           theatre=session["theatre"],
                           city=session["city"])

# ── Step 3: Select Timing ────────────────────────────────────────────────────
@app.route("/step3", methods=["POST"])
def step3():
    session["movie"] = request.form["movie"]
    return render_template("step3.html",
                           movie=session["movie"],
                           theatre=session["theatre"])

# ── Step 4: Seat Map ─────────────────────────────────────────────────────────
@app.route("/step4", methods=["POST"])
def step4():
    session["show_time"] = request.form["show_time"]
    session["show_date"] = request.form["show_date"]
    session["seat_type"] = request.form["seat_type"]

    # fetch already booked seats for this show
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("""
        SELECT seats FROM bookings
        WHERE movie=%s AND show_time=%s AND show_date=%s AND status='Confirmed'
    """, (session["movie"], session["show_time"], session["show_date"]))
    rows = cur.fetchall()
    cur.close(); conn.close()

    booked = set()
    for row in rows:
        for s in row[0].split(","):
            booked.add(s.strip())

    # build seat grid A1-E10
    rows_list = ["A","B","C","D","E"]
    cols      = list(range(1, 11))
    prices    = {"Regular": 200, "Premium": 300, "VIP": 500}
    price     = prices.get(session["seat_type"], 200)

    return render_template("step4.html",
                           rows=rows_list,
                           cols=cols,
                           booked=booked,
                           movie=session["movie"],
                           theatre=session["theatre"],
                           show_time=session["show_time"],
                           show_date=session["show_date"],
                           seat_type=session["seat_type"],
                           price=price)

# ── Confirm Booking ──────────────────────────────────────────────────────────
@app.route("/book", methods=["POST"])
def book():
    name      = request.form["name"]
    phone     = request.form["phone"]
    num_seats = int(request.form["num_seats"])
    movie     = session["movie"]
    theatre   = session["theatre"]
    show_time = session["show_time"]
    show_date = session["show_date"]
    seat_type = session["seat_type"]
    prices    = {"Regular": 200, "Premium": 300, "VIP": 500}
    price     = prices.get(seat_type, 200)

    conn = get_db()
    cur  = conn.cursor()

    # get already booked seats
    cur.execute("""
        SELECT seats FROM bookings
        WHERE movie=%s AND show_time=%s AND show_date=%s AND status='Confirmed'
    """, (movie, show_time, show_date))
    rows = cur.fetchall()
    booked = set()
    for row in rows:
        for s in row[0].split(","):
            booked.add(s.strip())

    # auto-allot seats
    all_seats = [f"{r}{c}" for r in ["A","B","C","D","E"] for c in range(1,11)]
    available = [s for s in all_seats if s not in booked]

    if len(available) < num_seats:
        cur.close(); conn.close()
        return render_template("error.html",
                               msg=f"Only {len(available)} seats available! Please choose fewer.")

    allotted  = available[:num_seats]
    seats_str = ", ".join(allotted)
    amount    = num_seats * price

    cur.execute("""
        INSERT INTO bookings
          (customer_name, phone, movie, theatre, show_time, show_date,
           seats, seat_type, total_amount, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'Confirmed')
    """, (name, phone, movie, theatre, show_time, show_date,
          seats_str, seat_type, amount))
    conn.commit()
    booking_id = cur.lastrowid
    cur.close(); conn.close()

    return render_template("confirm.html",
                           name=name,
                           movie=movie,
                           theatre=theatre,
                           show_time=show_time,
                           show_date=show_date,
                           seats=seats_str,
                           seat_type=seat_type,
                           amount=amount,
                           booking_id=booking_id)

# ── All Bookings Dashboard ───────────────────────────────────────────────────
@app.route("/dashboard")
def dashboard():
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM bookings ORDER BY booked_at DESC")
    bookings = cur.fetchall()
    cur.close(); conn.close()
    return render_template("dashboard.html", bookings=bookings)

# ── Cancel ───────────────────────────────────────────────────────────────────
@app.route("/cancel/<int:bid>")
def cancel(bid):
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("UPDATE bookings SET status='Cancelled' WHERE booking_id=%s", (bid,))
    conn.commit()
    cur.close(); conn.close()
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
