import io

import pytest
from PIL import Image

from app import create_app
from app.config import TestConfig
from app.extensions import db as _db
from app.models import Admin
from app.seed import seed_content


@pytest.fixture
def app(tmp_path):
    class Cfg(TestConfig):
        UPLOAD_FOLDER = tmp_path / "uploads"

    app = create_app(Cfg)
    with app.app_context():
        _db.create_all()
        seed_content()
        admin = Admin(username="owner")
        admin.set_password("correct-horse-battery")
        _db.session.add(admin)
        _db.session.commit()
        yield app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_client(client):
    r = client.post("/admin/login", data={"username": "owner", "password": "correct-horse-battery"})
    assert r.status_code == 302
    return client


def make_image(fmt="JPEG", size=(2400, 1600)):
    buf = io.BytesIO()
    Image.new("RGB", size, (120, 60, 160)).save(buf, fmt)
    buf.seek(0)
    return buf
