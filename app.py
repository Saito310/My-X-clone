from flask import Flask, request, jsonify, session, render_template
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = "secret_key_for_session"

# 保存ファイル
USERS_FILE = "users.json"
TWEETS_FILE = "tweets.json"


# --------- JSON 読み書き ----------
def load(filename):
    if not os.path.exists(filename):
        return [] if filename == TWEETS_FILE else {}
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def save(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# --------- メイン画面 ----------
@app.route("/")
def index():
    return render_template("index.html")


# --------- セッション確認 ----------
@app.route("/api/check_session")
def check_session():
    return jsonify({"logged_in": "user" in session})


# --------- 新規登録 ----------
@app.route("/api/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    display = data.get("display_name")

    users = load(USERS_FILE)

    if username in users:
        return jsonify({"error": "既に存在するユーザー名です"}), 400

    users[username] = {
        "password": password,
        "display": display
    }

    save(USERS_FILE, users)
    return jsonify({"success": True})


# --------- ログイン ----------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    users = load(USERS_FILE)

    if username not in users or users[username]["password"] != password:
        return jsonify({"error": "ユーザー名またはパスワードが間違っています"}), 403

    session["user"] = username
    return jsonify({"success": True})


# --------- ログアウト ----------
@app.route("/api/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    return jsonify({"success": True})


# --------- ツイート投稿 ----------
@app.route("/api/tweet", methods=["POST"])
def tweet():
    if "user" not in session:
        return jsonify({"error": "ログインが必要です"}), 403

    text = request.json.get("text", "")

    users = load(USERS_FILE)
    tweets = load(TWEETS_FILE)

    new_tweet = {
        "id": len(tweets) + 1,
        "user": session["user"],
        "display": users[session["user"]]["display"],
        "text": text,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "likes": [],
        "retweets": [],
        "replies": []
    }

    tweets.append(new_tweet)
    save(TWEETS_FILE, tweets)

    return jsonify({"success": True})


# --------- タイムライン取得 ----------
@app.route("/api/tweets")
def get_tweets():
    return jsonify(load(TWEETS_FILE)[::-1])


# --------- いいね ----------
@app.route("/api/like/<int:tweet_id>", methods=["POST"])
def like(tweet_id):
    if "user" not in session:
        return jsonify({"error": "ログインが必要です"}), 403

    tweets = load(TWEETS_FILE)
    user = session["user"]

    for t in tweets:
        if t["id"] == tweet_id:
            if user in t["likes"]:
                t["likes"].remove(user)
            else:
                t["likes"].append(user)
            break

    save(TWEETS_FILE, tweets)
    return jsonify({"success": True})


# --------- リツイート ----------
@app.route("/api/retweet/<int:tweet_id>", methods=["POST"])
def retweet(tweet_id):
    if "user" not in session:
        return jsonify({"error": "ログインが必要です"}), 403

    tweets = load(TWEETS_FILE)
    user = session["user"]

    for t in tweets:
        if t["id"] == tweet_id:
            if user in t["retweets"]:
                t["retweets"].remove(user)
            else:
                t["retweets"].append(user)
            break

    save(TWEETS_FILE, tweets)
    return jsonify({"success": True})


# --------- リプライ ----------
@app.route("/api/reply/<int:tweet_id>", methods=["POST"])
def reply(tweet_id):
    if "user" not in session:
        return jsonify({"error": "ログインが必要です"}), 403

    tweets = load(TWEETS_FILE)
    users = load(USERS_FILE)

    text = request.json.get("text", "")

    for t in tweets:
        if t["id"] == tweet_id:
            t["replies"].append({
                "user": session["user"],
                "display": users[session["user"]]["display"],
                "text": text,
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            break

    save(TWEETS_FILE, tweets)
    return jsonify({"success": True})


# --------- 起動 ----------
if __name__ == "__main__":
    app.run(debug=True)
