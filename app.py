from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB = "books.db"

# -------------------- DB Helper --------------------

def query(sql, params=(), fetch=False):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(sql, params)
    data = cur.fetchall() if fetch else None
    conn.commit()
    conn.close()
    return data

# -------------------- CRUD FUNCTIONS --------------------

# Get all books but only active (not deleted)
def get_all_books():
    return query("""
        SELECT 
            ISBN,
            Title,
            Copyright,
            Edition,
            Price,
            Quantity,
            Price * Quantity AS total
        FROM books
        WHERE deleted = 0
    """, fetch=True)

# Get single book (must not be deleted)
def get_book(isbn):
    rows = query("""
        SELECT ISBN, Title, Copyright, Edition, Price, Quantity
        FROM books
        WHERE ISBN = ? AND deleted = 0
    """, (isbn,), fetch=True)
    return rows[0] if rows else None

# Add a new book
def add_book(isbn, title, copyright, edition, price, quantity):
    query("""
        INSERT INTO books(ISBN, Title, Copyright, Edition, Price, Quantity)
        VALUES(?,?,?,?,?,?)
    """, (isbn, title, copyright, edition, price, quantity))

# Update book data
def update_book(isbn, title, copyright, edition, price, quantity):
    query("""
        UPDATE books SET Title=?, Copyright=?, Edition=?, 
        Price=?, Quantity=? WHERE ISBN=?
    """, (title, copyright, edition, price, quantity, isbn))

# Soft delete book
def delete_book(isbn):
    query("UPDATE books SET deleted = 1 WHERE ISBN=?", (isbn,))

# -------------------- ROUTES --------------------

@app.route("/")
def index():
    books = get_all_books() or []
    total_books = sum(int(b[5]) for b in books)
    grand_total = sum(float(b[6]) for b in books)

    prompt = request.args.get("prompt", "")

    return render_template("books.html",
                           books=books,
                           total_books=total_books,
                           grand_total=grand_total,
                           prompt=prompt,
                           form=None)

# ---- SEARCH ----
@app.route("/search", methods=["POST"])
def search():
    isbn = request.form["isbn"]
    book = get_book(isbn)

    books = get_all_books() or []
    total_books = sum(int(b[5]) for b in books)
    grand_total = sum(float(b[6]) for b in books)

    if not book:
        return render_template("books.html",
                               books=books,
                               total_books=total_books,
                               grand_total=grand_total,
                               prompt="ITEM NOT FOUND",
                               form=None)

    return render_template("books.html",
                           books=books,
                           total_books=total_books,
                           grand_total=grand_total,
                           prompt="ITEM IS FOUND",
                           form=book)

# ---- ADD ----
@app.route("/add", methods=["POST"])
def add():
    isbn = request.form["isbn"]

    # Prevent duplicates
    if get_book(isbn):
        books = get_all_books() or []
        total_books = sum(int(b[5]) for b in books)
        grand_total = sum(float(b[6]) for b in books)

        return render_template("books.html",
                               books=books,
                               total_books=total_books,
                               grand_total=grand_total,
                               prompt="RECORD ALREADY EXISTS",
                               form=None)

    add_book(isbn,
             request.form["title"],
             request.form["copyright"],
             request.form["edition"],
             request.form["price"],
             request.form["quantity"])

    return redirect(url_for("index", prompt="RECORD SUCCESSFULLY ADDED"))

# ---- EDIT ----
@app.route("/edit", methods=["POST"])
def edit():
    isbn = request.form["isbn"]

    if not get_book(isbn):
        books = get_all_books() or []
        total_books = sum(int(b[5]) for b in books)
        grand_total = sum(float(b[6]) for b in books)

        return render_template("books.html",
                               books=books,
                               total_books=total_books,
                               grand_total=grand_total,
                               prompt="NO RECORD TO EDIT",
                               form=None)

    update_book(isbn,
                request.form["title"],
                request.form["copyright"],
                request.form["edition"],
                request.form["price"],
                request.form["quantity"])

    return redirect(url_for("index", prompt="RECORD SUCCESSFULLY UPDATED"))

@app.route("/delete", methods=["POST"])
def delete():
    isbn = request.form["isbn"]

    if not get_book(isbn):
        books = get_all_books() or []
        total_books = sum(int(b[5]) for b in books)
        grand_total = sum(float(b[6]) for b in books)

        return render_template("books.html",
                               books=books,
                               total_books=total_books,
                               grand_total=grand_total,
                               prompt="NO RECORD TO DELETE",
                               form=None)

    delete_book(isbn)
    return redirect(url_for("index", prompt="RECORD SUCCESSFULLY DELETED"))

if __name__ == "__main__":
    app.run(debug=True)
