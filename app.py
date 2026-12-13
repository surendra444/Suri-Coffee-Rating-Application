from flask import Flask, render_template, redirect, url_for
import sqlite3
import os
app = Flask(__name__)

DATABASE = "coffee.db"

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS coffee_votes (
            name TEXT PRIMARY KEY,
            votes INTEGER DEFAULT 0
        )
    """)

    coffees = [
        "Cappuccino",
        "Espresso",
        "Latte",
        "Mocha",
        "Americano"
    ]

    for coffee in coffees:
        conn.execute("""
            INSERT OR IGNORE INTO coffee_votes (name, votes)
            VALUES (?, 0)
        """, (coffee,))

    conn.commit()
    conn.close()


@app.route("/")
def home():

    conn = get_db()

    rows = conn.execute("""
        SELECT * FROM coffee_votes
        ORDER BY votes DESC, name ASC
    """).fetchall()

    total_votes = sum(row["votes"] for row in rows)

    coffees = []

    for row in rows:
        percentage = (
            row["votes"] / total_votes * 100
            if total_votes > 0 else 0
        )

        coffees.append({
            "name": row["name"],
            "votes": row["votes"],
            "percentage": round(percentage, 1)
        })

    leader = (
        coffees[0]
        if coffees and coffees[0]["votes"] > 0
        else None
    )

    conn.close()

    return render_template(
        "index.html",
        coffees=coffees,
        leader=leader,
        total_votes=total_votes
    )


@app.route("/vote/<name>", methods=["POST"])
def vote(name):

    conn = get_db()

    conn.execute("""
        UPDATE coffee_votes
        SET votes = votes + 1
        WHERE name = ?
    """, (name,))

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():

    conn = get_db()

    conn.execute("""
        UPDATE coffee_votes
        SET votes = 0
    """)

    conn.commit()
    conn.close()

    return redirect(url_for("home"))
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

