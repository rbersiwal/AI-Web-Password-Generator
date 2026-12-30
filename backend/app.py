import os

from flask import Flask, jsonify, request, send_from_directory, session
from werkzeug.security import check_password_hash, generate_password_hash

from .database import get_db, init_db
from .encryption import decrypt_text, encrypt_text
from .generator import generate_memorable_password, generate_password


def create_app(test_config=None):
    app = Flask(__name__, static_folder="../frontend", static_url_path="")
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY", "dev-change-this-secret"),
        DATABASE=os.getenv("DATABASE_URL", "sqlite:///passwords.db"),
        FERNET_KEY=os.getenv("FERNET_KEY", ""),
        OPENAI_API_KEY=os.getenv("OPENAI_API_KEY", ""),
        GO_SERVICE_URL=os.getenv("GO_SERVICE_URL", "http://127.0.0.1:8081"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    if test_config:
        app.config.update(test_config)

    with app.app_context():
        init_db()

    @app.get("/")
    def home():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/api/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/register")
    def register():
        data = request.get_json(silent=True) or {}
        username = data.get("username", "").strip()
        password = data.get("password", "")

        if len(username) < 3 or len(password) < 8:
            return jsonify(
                error="Username must be 3+ characters and password at least 8."
            ), 400

        db = get_db()

        try:
            db.execute(
                "INSERT INTO users(username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            db.commit()
        except Exception:  # noqa: BLE001
            db.rollback()
            return jsonify(error="Username already exists."), 409

        return jsonify(message="Account created. You can now log in."), 201

    @app.post("/api/login")
    def login():
        data = request.get_json(silent=True) or {}
        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?",
            (data.get("username", "").strip(),),
        ).fetchone()

        if not user or not check_password_hash(
            user["password_hash"], data.get("password", "")
        ):
            return jsonify(error="Invalid username or password."), 401

        session.clear()
        session["user_id"] = user["id"]
        session["username"] = user["username"]

        return jsonify(username=user["username"])

    @app.post("/api/logout")
    def logout():
        session.clear()
        return jsonify(message="Logged out.")

    @app.get("/api/me")
    def me():
        if "user_id" not in session:
            return jsonify(authenticated=False), 401

        return jsonify(authenticated=True, username=session["username"])

    @app.post("/api/generate")
    def generate():
        data = request.get_json(silent=True) or {}

        try:
            length = int(data.get("length", 16))
        except (TypeError, ValueError):
            return jsonify(error="Length must be a number."), 400

        if not 8 <= length <= 64:
            return jsonify(error="Length must be between 8 and 64."), 400

        options = {
            key: bool(data.get(key, default))
            for key, default in {
                "uppercase": True,
                "lowercase": True,
                "numbers": True,
                "symbols": True,
            }.items()
        }

        if not any(options.values()):
            return jsonify(error="Select at least one character type."), 400

        password = generate_password(length, options)
        return jsonify(password=password)

    @app.post("/api/generate/memorable")
    def memorable():
        data = request.get_json(silent=True) or {}
        prompt = str(data.get("preferences", ""))[:200]

        password, source = generate_memorable_password(
            prompt, app.config["OPENAI_API_KEY"]
        )

        return jsonify(password=password, source=source)

    @app.get("/api/passwords")
    def list_passwords():
        if "user_id" not in session:
            return jsonify(error="Please log in."), 401

        rows = get_db().execute(
            "SELECT id, label, encrypted_password, created_at "
            "FROM saved_passwords WHERE user_id = ? ORDER BY id DESC",
            (session["user_id"],),
        ).fetchall()

        items = []

        for row in rows:
            try:
                value = decrypt_text(
                    row["encrypted_password"],
                    app.config["FERNET_KEY"],
                )
            except Exception:  # noqa: BLE001
                value = "[Unable to decrypt]"

            items.append({
                "id": row["id"],
                "label": row["label"],
                "password": value,
                "created_at": row["created_at"],
            })

        return jsonify(passwords=items)

    @app.post("/api/passwords")
    def save_password():
        if "user_id" not in session:
            return jsonify(error="Please log in."), 401

        data = request.get_json(silent=True) or {}
        label = str(data.get("label", "Untitled"))[:80]
        password = str(data.get("password", ""))

        if not password or len(password) > 256:
            return jsonify(error="Provide a valid password."), 400

        try:
            encrypted = encrypt_text(password, app.config["FERNET_KEY"])
        except Exception as exc:  # noqa: BLE001
            return jsonify(
                error=f"Encryption is not configured correctly: {exc}"
            ), 500

        db = get_db()
        db.execute(
            "INSERT INTO saved_passwords(user_id, label, encrypted_password) "
            "VALUES (?, ?, ?)",
            (session["user_id"], label, encrypted),
        )
        db.commit()

        return jsonify(message="Password saved securely."), 201

    @app.delete("/api/passwords/<int:password_id>")
    def delete_password(password_id):
        if "user_id" not in session:
            return jsonify(error="Please log in."), 401

        db = get_db()
        db.execute(
            "DELETE FROM saved_passwords WHERE id = ? AND user_id = ?",
            (password_id, session["user_id"]),
        )
        db.commit()

        return jsonify(message="Deleted.")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)