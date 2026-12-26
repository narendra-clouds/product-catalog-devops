import os
import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)

def run(sql, args=None):
    with pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.environ["DB_PASS"],
        database=os.getenv("DB_NAME", "productcatalog"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    ) as conn, conn.cursor() as cur:
        cur.execute(sql, args)
        return cur.fetchall(), cur.lastrowid, cur.rowcount

def init_db():
    run("""CREATE TABLE IF NOT EXISTS products (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        price DECIMAL(10,2) NOT NULL)""")

@app.get("/health")
def health():
    return jsonify(status="healthy")

@app.get("/api/products")
def list_products():
    rows, _, _ = run("SELECT * FROM products")
    return jsonify(rows)

@app.post("/api/products")
def add_product():
    data = request.get_json(silent=True) or {}
    if "name" not in data or "price" not in data:
        return jsonify(error="name and price are required"), 400
    _, new_id, _ = run("INSERT INTO products (name, price) VALUES (%s, %s)",
                       (data["name"], data["price"]))
    return jsonify(id=new_id), 201

@app.delete("/api/products/<int:pid>")
def delete_product(pid):
    _, _, count = run("DELETE FROM products WHERE id=%s", (pid,))
    if count == 0:
        return jsonify(error="not found"), 404
    return "", 204

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)