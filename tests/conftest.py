import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
from app import create_app
from cryptography.fernet import Fernet

@pytest.fixture()
def app(tmp_path):
    key = Fernet.generate_key().decode()
    app = create_app({"TESTING": True, "SECRET_KEY": "test-secret",
        "DATABASE": f"sqlite:///{tmp_path / 'test.db'}", "FERNET_KEY": key,
        "OPENAI_API_KEY": ""})
    yield app

@pytest.fixture()
def client(app):
    return app.test_client()
