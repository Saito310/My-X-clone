from flask import Flask, render_template, request, redirect, session
from functools import wraps
import json
import os

app = Flask(__name__)
app.secret_key = "secret_key"

USERS_FILE = "users.json"
TWEETS_FILE = "tweets.json"


# ===== 初期ファイル保証 =====
def ensure_file(path):
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False)

ensure_file(USERS_FILE)
ensure_file(TWEETS_FILE)


# ===== ログイン必須デコレータ =====
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    return wrapper


# ===== 新規登録 =====
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)

        for u in users:
            if u["username"] == username:
                return "このユーザー名は既に使われています"

        users.append({
            "username": username,
            "password": password
        })

        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, ensure_ascii=False)

        session["user"] = username
        return redirect("/")

    return render_template("auth/register.html")


# ===== ログイン =====
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        with open(USERS_FILE, "r", encoding="utf-8") as f:
            users = json.load(f)

        for u in users:
            if u["username"] == username and u["password"] == password:
                session["user"] = username
                return redirect("/")

        return "ログイン失敗"

    return render_template("auth/login.html")


# ===== ログアウト =====
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# ===== メイン画面（X本体） =====
@app.route("/", methods=["GET", "POST"])
@login_required
def home():
    if request.method == "POST":
        content = request.form["content"]

        with open(TWEETS_FILE, "r", encoding="utf-8") as f:
            tweets = json.load(f)

        tweets.insert(0, {
            "user": session["user"],
            "content": content
        })

        with open(TWEETS_FILE, "w", encoding="utf-8") as f:
            json.dump(tweets, f, ensure_ascii=False)

    with open(TWEETS_FILE, "r", encoding="utf-8") as f:
        tweets = json.load(f)

    return render_template(
        "index.html",
        tweets=tweets,
        user=session["user"]
    )


if __name__ == "__main__":
    app.run(debug=True)
