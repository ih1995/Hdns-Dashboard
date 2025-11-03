from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd
from collections import Counter, defaultdict
import configparser
import os
import random
# ------------------------------------------------------------------------------------------------------------------- #

app = Flask(__name__)
app.secret_key = "hdns_dashboard_secret"

# Load config file
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "/opt/Hdns-Dashboard/Hdns-Dashboard.conf")
config = configparser.ConfigParser()
config.read(CONFIG_PATH)

HOST = config.get("server", "host", fallback="0.0.0.0")
PORT = config.getint("server", "port", fallback=5000)
DEBUG = config.getboolean("server", "debug", fallback=False)
LOG_FILE = config.get("log", "log_file", fallback="/opt/Hdns/queries.log")

# --- Read admin credentials from config ---
ADMIN_USER = config.get("auth", "admin_user", fallback="admin")
ADMIN_PASS = config.get("auth", "admin_pass", fallback="admin")
# ------------------------------------------------------------------------------------------------------------------- #


# --- Flask setup --------------------------------------------------------------------------------------------------- #
app = Flask(__name__, template_folder='templates')
app.secret_key = "hdns_dashboard_secret"
# ------------------------------------------------------------------------------------------------------------------- #


# -- Main Functions ------------------------------------------------------------------------------------------------- #
def read_log():
    """Read log file and create DataFrame with columns: src_ip, domain"""
    if not os.path.exists(LOG_FILE):
        return pd.DataFrame(columns=["src_ip", "domain"])

    rows = []
    with open(LOG_FILE, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                rows.append(parts)
    df = pd.DataFrame(rows, columns=["src_ip", "domain"])
    return df
# ------------------------------------------------------------------------------------------------------------------- #


# -- Main Route ----------------------------------------------------------------------------------------------------- #
@app.route("/")
def index():
    images = ["7.jpg"]

    prev_image = session.get("last_image")
    available_images = [img for img in images if img != prev_image] or images
    selected_image = random.choice(available_images)

    session["last_image"] = selected_image
    return render_template("landing.html", image_filename=selected_image)

@app.route("/")
def landing():
    return render_template("landing.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        u = request.form.get("username")
        p = request.form.get("password")
        if u == ADMIN_USER and p == ADMIN_PASS:
            session["user_id"] = u
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid credentials"
    return render_template("login.html", error=error)

@app.route("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    df = read_log()

    total_requests = len(df)
    unique_ips = df["src_ip"].nunique() if not df.empty else 0

    if not df.empty:
        # --- Top 10 Domains ---
        top_domains = (
            df["domain"]
            .value_counts()
            .head(10)
            .reset_index()
            .rename(columns={"index": "domain", "domain": "count"})
        )
        top_domains.columns = ["domain", "count"]

        # --- Top 10 Source IPs ---
        top_ips = (
            df["src_ip"]
            .value_counts()
            .head(10)
            .reset_index()
            .rename(columns={"index": "src_ip", "src_ip": "count"})
        )
        top_ips.columns = ["src_ip", "count"]
    else:
        top_domains = pd.DataFrame(columns=["domain", "count"])
        top_ips = pd.DataFrame(columns=["src_ip", "count"])

    return render_template(
        "dashboard.html",
        total_requests=total_requests,
        unique_ips=unique_ips,
        top_domains=top_domains.to_dict("records"),
        top_ips=top_ips.to_dict("records"),
    )

# ------------------------------------------------------------------------------------------------------------------- #
if __name__ == "__main__":
    app.run(host=HOST, port=PORT, debug=DEBUG)
