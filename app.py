from flask import Flask, render_template, request, jsonify
import sqlite3, time

app = Flask(__name__)
DB = "food.db"

def init():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT,
            ts TEXT
        )
    """)
    conn.commit()
    conn.close()

init()

def query_all():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT item, ts FROM orders ORDER BY id DESC")
    data = [{"item":i[0], "time":i[1]} for i in c.fetchall()]
    conn.close()
    return data

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/order", methods=["POST"])
def order():
    item = request.json["item"]
    ts = time.strftime("%H:%M:%S")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("INSERT INTO orders(item,ts) VALUES(?,?)",(item,ts))
    conn.commit()
    conn.close()

    return {"ok":True}

@app.route("/api/orders")
def orders():
    return jsonify(query_all())

@app.route("/api/stats")
def stats():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT item, COUNT(*) FROM orders GROUP BY item ORDER BY COUNT(*) DESC")
    data = [{"item":i[0],"count":i[1]} for i in c.fetchall()]
    conn.close()
    return jsonify(data)

@app.route("/api/clear", methods=["POST"])
def clear():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DELETE FROM orders")
    conn.commit()
    conn.close()
    return {"ok":True}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)