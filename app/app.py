"""
VulnLab - Kasıtlı olarak güvenlik açığı barındıran demo web uygulaması.

*** SADECE EĞİTİM AMAÇLIDIR. SADECE localhost / 127.0.0.1 ÜZERİNDE ÇALIŞTIRIN. ***

Bu uygulama bilinçli olarak SQL Injection ve Reflected XSS açıkları içerir.
Amaç, bu açıkların nasıl çalıştığını ve nasıl tespit edileceğini/önleneceğini
güvenli, izole bir ortamda öğrenmektir. Gerçek/prod bir ortamda ASLA
kullanmayın veya internete açmayın.
"""
import sqlite3
from pathlib import Path

from flask import Flask, request

app = Flask(__name__)
DB_PATH = Path(__file__).parent / "vulnlab.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS users")
    conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.execute("INSERT INTO users (username, password) VALUES ('admin', 'S3cretAdminPass!')")
    conn.execute("INSERT INTO users (username, password) VALUES ('guest', 'guest123')")
    conn.commit()
    conn.close()


PAGE = """<!doctype html>
<html><head><title>VulnLab</title></head>
<body style="font-family: sans-serif; max-width: 640px; margin: 40px auto;">
<h1>VulnLab (Educational Only)</h1>
<nav><a href="/">Home</a> | <a href="/login">Login (SQLi demo)</a> | <a href="/search">Search (XSS demo)</a></nav>
<hr>
{body}
</body></html>"""


@app.route("/")
def home():
    body = """
    <p>Bu uygulama bilinçli olarak güvensizdir; sadece eğitim amaçlıdır.</p>
    <ul>
      <li><a href="/login">/login</a> — SQL Injection demosu (login bypass)</li>
      <li><a href="/search">/search</a> — Reflected XSS demosu</li>
    </ul>
    """
    return PAGE.format(body=body)


@app.route("/login", methods=["GET", "POST"])
def login():
    result = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # GÜVENSİZ: kullanıcı girdisi doğrudan SQL sorgusuna ekleniyor (SQL Injection).
        # Doğru yaklaşım: parametreli sorgu, örn.
        #   cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        conn = sqlite3.connect(DB_PATH)
        try:
            cur = conn.execute(query)
            row = cur.fetchone()
        except sqlite3.Error as e:
            row = None
            result = f"<p style='color:red'>DB error: {e}</p>"
        conn.close()

        if row:
            result = f"<p style='color:green'>Login successful as '{row[1]}' (id={row[0]})</p>"
        elif not result:
            result = "<p style='color:red'>Login failed.</p>"

    body = f"""
    <form method="post">
      Username: <input name="username"><br>
      Password: <input name="password" type="password"><br>
      <button type="submit">Login</button>
    </form>
    {result}
    <p><small>Deneme: username = <code>' OR '1'='1</code></small></p>
    """
    return PAGE.format(body=body)


@app.route("/search")
def search():
    q = request.args.get("q", "")

    # GÜVENSİZ: kullanıcı girdisi HTML-escape edilmeden sayfaya basılıyor (Reflected XSS).
    # Doğru yaklaşım: Jinja2 auto-escaping kullanmak (render_template ile {{ q }})
    # ya da markupsafe.escape(q) ile manuel escape etmek.
    body = f"""
    <form method="get">
      Search: <input name="q" value="{q}"><button type="submit">Go</button>
    </form>
    <p>Results for: {q}</p>
    <p><small>Deneme: q = <code>&lt;script&gt;alert(1)&lt;/script&gt;</code></small></p>
    """
    return PAGE.format(body=body)


if __name__ == "__main__":
    init_db()
    print("[*] VulnLab starting on http://127.0.0.1:5000 (localhost only, by design)")
    print("[*] EDUCATIONAL USE ONLY — do not expose this app to any network.")
    app.run(host="127.0.0.1", port=5000, debug=False)
