from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user

views = Blueprint('views', __name__)

# -------------------- HOME / DASHBOARD --------------------
@views.route('/')
@login_required
def home():
    return render_template('home.html', user=current_user)


# -------------------- BIN-SCAN PAGE --------------------
@views.route('/lets-scan')
@login_required
def lets_scan():
    """
    Redirects the user to the Streamlit waste classifier.
    Make sure Streamlit is running manually before clicking.
    """
    return redirect("http://localhost:8501")  # Streamlit URL


# -------------------- SCRAPTRACK PAGE --------------------
@views.route('/lets-track')
@login_required
def lets_track():
    return render_template('lets_track.html', user=current_user)
