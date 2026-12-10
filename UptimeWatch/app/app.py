
from flask import Flask, render_template, request, redirect, url_for
import requests
import time
import mysql.connector
import os
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
load_dotenv(override=True)
app = Flask(__name__)
scheduler = BackgroundScheduler()

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "uptimewatch"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

def check_website(url):
    try:
        start_time = time.time()
        response = requests.get(url, timeout=10)
        response_time = round((time.time() - start_time) * 1000, 2)

        if response.status_code < 400:
            status = "UP"
        else:
            status = "DOWN"

        return {
            "status": status,
            "response_time": response_time,
            "status_code": response.status_code
        }

    except requests.RequestException:
        return {
            "status": "DOWN",
            "response_time": 0,
            "status_code": "Error"
        }

def save_history(cursor, website_id, result):
    cursor.execute(
        """INSERT INTO monitoring_history
        (website_id, status, response_time, status_code)
        VALUES (%s, %s, %s, %s)""",
        (
            website_id,
            result["status"],
            result["response_time"],
            str(result["status_code"])
        )
    )

def monitor_websites():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT id, url FROM websites")
    websites = cursor.fetchall()

    for website in websites:
        result = check_website(website["url"])

        cursor.execute(
            """UPDATE websites
            SET status = %s, response_time = %s, status_code = %s
            WHERE id = %s""",
            (
                result["status"],
                result["response_time"],
                str(result["status_code"]),
                website["id"]
            )
        )

        save_history(cursor, website["id"], result)

    db.commit()
    cursor.close()
    db.close()

@app.route("/")
def home():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM websites ORDER BY id")
    websites = cursor.fetchall()

    for website in websites:
        cursor.execute(
            """SELECT status, response_time, status_code
            FROM monitoring_history
            WHERE website_id = %s
            ORDER BY id DESC""",
            (website["id"],)
        )

        history = cursor.fetchall()
        website["history"] = history[:5]

        total_checks = len(history)
        successful_checks = sum(
            1 for record in history
            if record["status"] == "UP"
        )

        if total_checks > 0:
            website["uptime"] = round(
                successful_checks / total_checks * 100, 2
            )
        else:
            website["uptime"] = 0

    online = sum(1 for site in websites if site["status"] == "UP")
    offline = len(websites) - online

    cursor.close()
    db.close()

    return render_template(
        "index.html",
        websites=websites,
        total=len(websites),
        online=online,
        offline=offline
    )

@app.route("/add", methods=["POST"])
def add_website():
    url = request.form.get("url", "").strip()

    if url.startswith(("http://", "https://")):
        db = get_db_connection()
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT id FROM websites WHERE url = %s",
            (url,)
        )

        existing = cursor.fetchone()

        if not existing:
            result = check_website(url)

            cursor.execute(
                """INSERT INTO websites
                (url, status, response_time, status_code)
                VALUES (%s, %s, %s, %s)""",
                (
                    url,
                    result["status"],
                    result["response_time"],
                    str(result["status_code"])
                )
            )

            website_id = cursor.lastrowid
            save_history(cursor, website_id, result)

        db.commit()
        cursor.close()
        db.close()

    return redirect(url_for("home"))

@app.route("/check/<int:website_id>")
def check_again(website_id):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT id, url FROM websites WHERE id = %s",
        (website_id,)
    )

    website = cursor.fetchone()

    if website:
        result = check_website(website["url"])

        cursor.execute(
            """UPDATE websites
            SET status = %s, response_time = %s, status_code = %s
            WHERE id = %s""",
            (
                result["status"],
                result["response_time"],
                str(result["status_code"]),
                website_id
            )
        )

        save_history(cursor, website_id, result)

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("home"))

@app.route("/delete/<int:website_id>", methods=["POST"])
def delete_website(website_id):
    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM monitoring_history WHERE website_id = %s",
        (website_id,)
    )

    cursor.execute(
        "DELETE FROM websites WHERE id = %s",
        (website_id,)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    scheduler.add_job(
        func=monitor_websites,
        trigger="interval",
        seconds=60
    )


    scheduler.start()

    app.run(debug=True, use_reloader=False)
