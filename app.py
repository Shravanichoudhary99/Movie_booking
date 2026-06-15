from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "secret123"
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="12345",
        database="movie_booking"
    )

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]
        db = get_db(); cur = db.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        if user:
            session["user_id"] = user[0]
            session["name"] = user[1]
            return redirect("/movies")
        return render_template("index.html", error="Invalid login")
    return render_template("index.html")

@app.route("/register", methods=["POST"])
def register():
    db = get_db(); cur = db.cursor()
    cur.execute("INSERT INTO users (name,email,password) VALUES (%s,%s,%s)",
        (request.form["name"], request.form["email"], request.form["password"]))
    db.commit()
    return redirect("/")

@app.route("/movies")
def movies():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM movies")
    movies = cur.fetchall()
    return render_template("movies.html", movies=movies, name=session.get("name"))

@app.route("/showtimes/<int:movie_id>")
def showtimes(movie_id):
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM showtimes WHERE movie_id=%s", (movie_id,))
    shows = cur.fetchall()
    cur.execute("SELECT title FROM movies WHERE movie_id=%s", (movie_id,))
    movie = cur.fetchone()
    return render_template("seats.html", shows=shows, movie=movie)

@app.route("/book", methods=["POST"])
def book():
    user_id = session.get("user_id")
    show_id = request.form["show_id"]
    seat = request.form["seat"]
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT * FROM bookings WHERE show_id=%s AND seat_number=%s", (show_id, seat))
    if cur.fetchone():
        return "Seat already booked! Go back and pick another."
    cur.execute("INSERT INTO bookings (user_id, show_id, seat_number) VALUES (%s,%s,%s)",
        (user_id, show_id, seat))
    db.commit()
    return render_template("confirm.html", seat=seat, name=session.get("name"))

if __name__ == "__main__":
    app.run(debug=True)