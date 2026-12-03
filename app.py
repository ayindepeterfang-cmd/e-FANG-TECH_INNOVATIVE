import os
from datetime import datetime
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-only-change-this-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///fang_tech.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(40), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Idea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    category = db.Column(db.String(60), nullable=False)
    summary = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(30), default="Submitted")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    author = db.relationship("User", backref="ideas")
    comments = db.relationship("Comment", backref="idea", cascade="all, delete-orphan", lazy=True)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    idea_id = db.Column(db.Integer, db.ForeignKey("idea.id"), nullable=False)
    author = db.relationship("User")

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin:
            flash("Administrator access is required.", "warning")
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def index():
    latest = Idea.query.order_by(Idea.created_at.desc()).limit(3).all()
    return render_template("index.html", latest=latest, idea_count=Idea.query.count())

@app.route("/ideas")
def ideas():
    term = request.args.get("q", "").strip()
    query = Idea.query
    if term:
        query = query.filter(db.or_(Idea.title.ilike(f"%{term}%"),
                                    Idea.summary.ilike(f"%{term}%"),
                                    Idea.category.ilike(f"%{term}%")))
    return render_template("ideas.html", ideas=query.order_by(Idea.created_at.desc()).all(), term=term)

@app.route("/ideas/new", methods=["GET", "POST"])
@login_required
def new_idea():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        category = request.form.get("category", "").strip()
        summary = request.form.get("summary", "").strip()
        description = request.form.get("description", "").strip()
        if not all([title, category, summary, description]):
            flash("Please complete every field.", "warning")
        else:
            idea = Idea(title=title, category=category, summary=summary,
                        description=description, user_id=current_user.id)
            db.session.add(idea)
            db.session.commit()
            flash("Your idea has been submitted.", "success")
            return redirect(url_for("idea_detail", idea_id=idea.id))
    return render_template("idea_form.html")

@app.route("/ideas/<int:idea_id>", methods=["GET", "POST"])
def idea_detail(idea_id):
    idea = db.get_or_404(Idea, idea_id)
    if request.method == "POST":
        if not current_user.is_authenticated:
            return redirect(url_for("login"))
        body = request.form.get("body", "").strip()
        if body:
            db.session.add(Comment(body=body, user_id=current_user.id, idea_id=idea.id))
            db.session.commit()
            flash("Comment added.", "success")
            return redirect(url_for("idea_detail", idea_id=idea.id))
    return render_template("idea_detail.html", idea=idea)

@app.route("/learn")
def learn():
    resources = [
        ("Artificial intelligence", "Learn how machines identify patterns, generate content, and support decisions."),
        ("Robotics", "Explore machines that sense, plan, and act in the physical world."),
        ("Cybersecurity", "Understand how systems, networks, and people can be protected."),
        ("Clean technology", "Discover innovations that reduce environmental impact."),
        ("Space technology", "Explore satellites, launch systems, and future space missions."),
        ("Biotechnology", "Learn how biology and engineering combine to solve problems.")
    ]
    return render_template("learn.html", resources=resources)

@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or len(password) < 8:
            flash("Enter a username, valid email, and password of at least 8 characters.", "warning")
        elif User.query.filter(db.or_(User.username == username, User.email == email)).first():
            flash("That username or email is already registered.", "warning")
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("Welcome to the community!", "success")
            return redirect(url_for("index"))
    return render_template("auth.html", mode="Create account")

@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("index"))
    if request.method == "POST":
        user = User.query.filter_by(email=request.form.get("email", "").strip().lower()).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("index"))
        flash("Email or password was not recognized.", "warning")
    return render_template("auth.html", mode="Sign in")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/admin")
@admin_required
def admin():
    return render_template("admin.html", ideas=Idea.query.order_by(Idea.created_at.desc()).all())

@app.post("/admin/ideas/<int:idea_id>/status")
@admin_required
def update_status(idea_id):
    idea = db.get_or_404(Idea, idea_id)
    status = request.form.get("status")
    if status in {"Submitted", "Reviewing", "Selected", "Archived"}:
        idea.status = status
        db.session.commit()
        flash("Idea status updated.", "success")
    return redirect(url_for("admin"))

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
