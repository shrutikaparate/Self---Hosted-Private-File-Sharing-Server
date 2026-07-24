from flask import Flask, render_template, request, redirect, session, send_file, abort
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from database import get_connection
from config import BUCKET_NAME, AWS_REGION
from io import BytesIO
import boto3
import os
import logging

app = Flask(__name__)

app.secret_key = "DropLiteSecretKey123"

# ---------------- S3 Client ---------------- #

s3 = boto3.client(
    "s3",
    region_name=AWS_REGION
)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- REGISTER ---------------- #

# ---------------- REGISTER ---------------- #

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["fullname"]
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users(fullname, username, email, password)
            VALUES(%s, %s, %s, %s)
        """, (fullname, username, email, hashed_password))

        conn.commit()

        logging.info(f"New user registered: {username}")

        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")

# ---------------- LOGIN -------------------- #

# ---------------- LOGIN ---------------- #

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE username=%s",
            (username,)
        )

        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"], password):

            session["username"] = user["username"]
            session["role"] = user["role"]

            logging.info(
                f"User '{user['username']}' logged in."
            )

            return redirect("/dashboard")

        return "Invalid Username or Password"

    return render_template("login.html")
# ---------------- DASHBOARD ---------------- #

# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Get search value from URL
    search = request.args.get("search", "")

    # If user searched for a file
    if search:

        cursor.execute("""
            SELECT *
            FROM files
            WHERE uploaded_by = %s
            AND filename LIKE %s
            ORDER BY uploaded_at DESC
        """,
        (
            session["username"],
            "%" + search + "%"
        ))

    # If search box is empty, show all files
    else:

        cursor.execute("""
            SELECT *
            FROM files
            WHERE uploaded_by = %s
            ORDER BY uploaded_at DESC
        """,
        (
            session["username"],
        ))

    files = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        role=session["role"],
        files=files,
        search=search
    )
# ---------------- ADMIN ---------------- #

@app.route("/admin")
def admin():

    if "username" not in session:
        return redirect("/login")

    if session["role"]!="admin":
        return "Access Denied"

    conn=get_connection()
    cursor=conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users")
    users=cursor.fetchall()

    cursor.execute("SELECT * FROM files")
    files=cursor.fetchall()

    cursor.execute("SELECT COUNT(*) total_users FROM users")
    total_users=cursor.fetchone()["total_users"]

    cursor.execute("SELECT COUNT(*) total_files FROM files")
    total_files=cursor.fetchone()["total_files"]

    cursor.close()
    conn.close()

    return render_template(
        "admin.html",
        username=session["username"],
        users=users,
        files=files,
        total_users=total_users,
        total_files=total_files
    )


# ---------------- UPLOAD ---------------- #

# ---------------- UPLOAD ---------------- #

@app.route("/upload", methods=["GET", "POST"])
def upload():

    if "username" not in session:
        return redirect("/login")

    if request.method == "POST":

        file = request.files["file"]

        if file.filename == "":
            return "Please Select File"

        filename = secure_filename(file.filename)

        # Upload file directly to Amazon S3
        s3.upload_fileobj(
            file,
            BUCKET_NAME,
            filename
        )

        # Save metadata into MySQL
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO files
            (filename, s3_key, uploaded_by)
            VALUES (%s, %s, %s)
        """, (
            filename,
            filename,
            session["username"]
        ))

        conn.commit()

        logging.info(
            f"User '{session['username']}' uploaded '{filename}' to Amazon S3."
        )

        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("upload.html")
# ---------------- DOWNLOAD ---------------- #

@app.route("/download/<filename>")
def download(filename):

    if "username" not in session:
        return redirect("/login")

    try:

        file_stream = BytesIO()

        s3.download_fileobj(
            BUCKET_NAME,
            filename,
            file_stream
        )

        file_stream.seek(0)

        logging.info(
            f"User '{session['username']}' downloaded '{filename}' from Amazon S3."
        )

        return send_file(
            file_stream,
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:

        logging.error(str(e))

        return "Unable to download file."

# ---------------- DELETE ---------------- #
# ---------------- DELETE ---------------- #

@app.route("/delete/<int:file_id>")
def delete(file_id):

    if "username" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM files WHERE id=%s",
        (file_id,)
    )

    file = cursor.fetchone()

    if file is None:
        cursor.close()
        conn.close()
        abort(404)

    if file["uploaded_by"] != session["username"]:
        cursor.close()
        conn.close()
        abort(403)

    try:

        s3.delete_object(
            Bucket=BUCKET_NAME,
            Key=file["s3_key"]
        )

        cursor.execute(
            "DELETE FROM files WHERE id=%s",
            (file_id,)
        )

        conn.commit()

        logging.info(
            f"User '{session['username']}' deleted '{file['filename']}' from Amazon S3."
        )

    except Exception as e:

        logging.error(str(e))
        return "Unable to delete file."

    finally:

        cursor.close()
        conn.close()

    return redirect("/dashboard")
# ---------------- LOGOUT ---------------- #

# ---------------- LOGOUT ---------------- #

@app.route("/logout")
def logout():

    if "username" in session:
        logging.info(
            f"User '{session['username']}' logged out."
        )

    session.clear()

    return redirect("/")


# ---------------- RUN APPLICATION ---------------- #

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
