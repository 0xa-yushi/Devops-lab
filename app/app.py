"""Task Manager - Flask application (Login, CRUD, REST API, metrics, JSON logs)."""
import logging
import os
import time
from functools import wraps

from flask import (Flask, Response, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from flask_sqlalchemy import SQLAlchemy
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Histogram,
                               generate_latest)
from pythonjsonlogger import jsonlogger
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()

REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["endpoint"])
TASKS_CREATED = Counter("tasks_created_total", "Tasks created")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    tasks = db.relationship("Task", backref="owner", lazy=True, cascade="all, delete")


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    status = db.Column(db.String(20), default="todo")  # todo | doing | done
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "description": self.description,
                "status": self.status}


def setup_logging(app):
    handler = logging.StreamHandler()
    handler.setFormatter(jsonlogger.JsonFormatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    app.logger.handlers = [handler]
    app.logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))


def create_app(config=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-only-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///tasks.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["APP_VERSION"] = os.getenv("APP_VERSION", "1.0.0")
    if config:
        app.config.update(config)
    setup_logging(app)
    db.init_app(app)
    with app.app_context():
        db.create_all()

    def login_required(f):
        @wraps(f)
        def wrapper(*a, **kw):
            if "user_id" not in session:
                if request.path.startswith("/api/"):
                    return jsonify(error="authentication required"), 401
                return redirect(url_for("login"))
            return f(*a, **kw)
        return wrapper

    @app.before_request
    def start_timer():
        g.start = time.time()

    @app.after_request
    def record(resp):
        endpoint = request.endpoint or "unknown"
        if endpoint != "metrics":
            REQUESTS.labels(request.method, endpoint, resp.status_code).inc()
            LATENCY.labels(endpoint).observe(time.time() - g.get("start", time.time()))
            app.logger.info("request", extra={"method": request.method, "path": request.path,
                                              "status": resp.status_code})
        return resp

    # ---------- ops endpoints ----------
    @app.get("/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify(status="ok", version=app.config["APP_VERSION"])
        except Exception as exc:  # pragma: no cover
            app.logger.error("health check failed: %s", exc)
            return jsonify(status="db_error"), 503

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

    # ---------- auth ----------
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            u, p = request.form.get("username", "").strip(), request.form.get("password", "")
            if len(u) < 3 or len(p) < 6:
                flash("Username >= 3 chars and password >= 6 chars required", "danger")
            elif User.query.filter_by(username=u).first():
                flash("Username already taken", "danger")
            else:
                db.session.add(User(username=u, password_hash=generate_password_hash(p)))
                db.session.commit()
                flash("Registered. Please log in.", "success")
                return redirect(url_for("login"))
        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = User.query.filter_by(username=request.form.get("username", "")).first()
            if user and check_password_hash(user.password_hash, request.form.get("password", "")):
                session["user_id"], session["username"] = user.id, user.username
                return redirect(url_for("index"))
            flash("Invalid credentials", "danger")
        return render_template("login.html")

    @app.get("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    # ---------- web UI (CRUD) ----------
    @app.get("/")
    @login_required
    def index():
        tasks = Task.query.filter_by(user_id=session["user_id"]).order_by(Task.id.desc()).all()
        return render_template("index.html", tasks=tasks)

    @app.post("/tasks")
    @login_required
    def create_task():
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required", "danger")
        else:
            db.session.add(Task(title=title, description=request.form.get("description", ""),
                                user_id=session["user_id"]))
            db.session.commit()
            TASKS_CREATED.inc()
        return redirect(url_for("index"))

    @app.post("/tasks/<int:tid>/update")
    @login_required
    def update_task(tid):
        t = Task.query.filter_by(id=tid, user_id=session["user_id"]).first_or_404()
        t.title = request.form.get("title", t.title)
        t.status = request.form.get("status", t.status)
        db.session.commit()
        return redirect(url_for("index"))

    @app.post("/tasks/<int:tid>/delete")
    @login_required
    def delete_task(tid):
        t = Task.query.filter_by(id=tid, user_id=session["user_id"]).first_or_404()
        db.session.delete(t)
        db.session.commit()
        return redirect(url_for("index"))

    # ---------- REST API ----------
    @app.get("/api/tasks")
    @login_required
    def api_list():
        return jsonify([t.to_dict() for t in Task.query.filter_by(user_id=session["user_id"])])

    @app.post("/api/tasks")
    @login_required
    def api_create():
        data = request.get_json(silent=True) or {}
        if not data.get("title"):
            return jsonify(error="title is required"), 400
        t = Task(title=data["title"], description=data.get("description", ""),
                 status=data.get("status", "todo"), user_id=session["user_id"])
        db.session.add(t)
        db.session.commit()
        TASKS_CREATED.inc()
        return jsonify(t.to_dict()), 201

    @app.get("/api/tasks/<int:tid>")
    @login_required
    def api_get(tid):
        return jsonify(Task.query.filter_by(id=tid, user_id=session["user_id"]).first_or_404().to_dict())

    @app.put("/api/tasks/<int:tid>")
    @login_required
    def api_update(tid):
        t = Task.query.filter_by(id=tid, user_id=session["user_id"]).first_or_404()
        data = request.get_json(silent=True) or {}
        for f in ("title", "description", "status"):
            if f in data:
                setattr(t, f, data[f])
        db.session.commit()
        return jsonify(t.to_dict())

    @app.delete("/api/tasks/<int:tid>")
    @login_required
    def api_delete(tid):
        t = Task.query.filter_by(id=tid, user_id=session["user_id"]).first_or_404()
        db.session.delete(t)
        db.session.commit()
        return "", 204

    # ---------- error handling ----------
    @app.errorhandler(404)
    def not_found(_):
        if request.path.startswith("/api/"):
            return jsonify(error="not found"), 404
        return render_template("error.html", code=404, msg="Page not found"), 404

    @app.errorhandler(500)
    def server_error(e):  # pragma: no cover
        app.logger.error("unhandled error: %s", e)
        if request.path.startswith("/api/"):
            return jsonify(error="internal server error"), 500
        return render_template("error.html", code=500, msg="Something went wrong"), 500

    return app


app = create_app() if os.getenv("FLASK_SKIP_AUTOCREATE") != "1" else None

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
