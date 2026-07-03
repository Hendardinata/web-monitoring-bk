from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from werkzeug.security import check_password_hash
from app.utils.db import get_db
from app.models.user_model import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        if current_user.role == "orang_tua":
            return redirect(url_for("parent.dashboard"))
        elif current_user.role == "siswa":
            return redirect(url_for("dashboard.siswa_dashboard"))
        return redirect(url_for("dashboard.index"))

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        role_input = request.form.get("role")

        db = get_db()
        user_data = db.users.find_one({"username": username})

        if user_data:
            db_role = user_data.get("role", "admin")
            if db_role != "admin":
                if not role_input:
                    flash("Anda harus memilih Role untuk login", "danger")
                    return render_template("auth/login.html")
                elif role_input != db_role:
                    flash("Role tidak sesuai", "danger")
                    return render_template("auth/login.html")

            if check_password_hash(user_data["password"], password):
                user = User(user_data)
                login_user(user)
                if user.role == "orang_tua":
                    return redirect(url_for("parent.dashboard"))
                elif user.role == "siswa":
                    return redirect(url_for("dashboard.siswa_dashboard"))
                return redirect(url_for("dashboard.index"))
            else:
                flash("Password salah", "danger")
        else:
            flash("Username tidak ditemukan di database", "danger")

    return render_template("auth/login.html")

@auth_bp.route("/logout")
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
