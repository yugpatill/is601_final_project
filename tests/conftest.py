import socket
import subprocess
import time
import logging
from typing import Generator, Dict, List
from contextlib import contextmanager

import pytest
import requests
from faker import Faker
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from playwright.sync_api import sync_playwright, Browser, Page
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_engine, get_sessionmaker
from app.models.user import User
from app.core.config import settings
from app.database_init import init_db, drop_db
import uuid

# ======================================================================================
# Logging
# ======================================================================================
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

fake = Faker()
Faker.seed(12345)

# ======================================================================================
# DB session factory
# ======================================================================================
test_engine = get_engine(database_url=settings.DATABASE_URL)
TestingSessionLocal = get_sessionmaker(engine=test_engine)

# ======================================================================================
# BASIC CLIENT
# ======================================================================================
@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def client_with_user(db_session):
    """
    Creates a test user + authenticated TestClient with Bearer token.
    """
    user = User(
        first_name="Test",
        last_name="User",
        email="test_profile@example.com",
        username="profileuser",
        password=User.hash_password("InitialPass123!")
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    token = User.create_access_token({"sub": str(user.id)})
    c = TestClient(app)
    c.headers.update({"Authorization": f"Bearer {token}"})

    return c, user


def create_fake_user() -> Dict[str, str]:
    return {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "email": fake.unique.email(),
        "username": fake.unique.user_name(),
        "password": fake.password(length=12)
    }


# ======================================================================================
# MANAGED DB SESSION
# ======================================================================================
@contextmanager
def managed_db_session():
    session = TestingSessionLocal()
    try:
        yield session
    except SQLAlchemyError as e:
        logger.error(f"DB error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


# ======================================================================================
# DATABASE SETUP/TEARDOWN
# ======================================================================================
@pytest.fixture(scope="session", autouse=True)
def setup_test_database(request):
    logger.info("Setting up test DB...")
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    init_db()
    yield
    if not request.config.getoption("--preserve-db"):
        logger.info("Dropping test DB...")
        drop_db()


@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@pytest.fixture
def fake_user_data():
    return create_fake_user()


@pytest.fixture
def test_user(db_session):
    user_data = create_fake_user()
    user = User(**user_data)
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


# ======================================================================================
# FIXED FIXTURE — NO DUPLICATES ANYMORE
# ======================================================================================
@pytest.fixture
def seed_users(db_session):
    """Creates 3 UNIQUE users for test_query_methods."""
    users = []
    for i in range(3):
        uid = uuid.uuid4().hex  # ensures uniqueness

        data = {
            "first_name": f"User{i}",
            "last_name": f"Test{i}",
            "email": f"user{i}_{uid}@example.com",
            "username": f"user{i}_{uid}",
            "password": "TestPass123"
        }

        u = User.register(db_session, data)
        users.append(u)

    db_session.commit()
    return users


# ======================================================================================
# FASTAPI SERVER FOR PLAYWRIGHT / E2E
# ======================================================================================
def find_available_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def wait_for_server(url, timeout=30):
    start = time.time()
    while time.time() - start < timeout:
        try:
            if requests.get(url).status_code == 200:
                return True
        except:
            time.sleep(1)
    return False


@pytest.fixture(scope="session")
def fastapi_server():
    base_port = 8000
    url = f"http://127.0.0.1:{base_port}/"

    if socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect_ex(("127.0.0.1", base_port)) == 0:
        base_port = find_available_port()
        url = f"http://127.0.0.1:{base_port}/"

    proc = subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(base_port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    if not wait_for_server(url + "health"):
        proc.terminate()
        raise RuntimeError("Server failed to start")

    yield url
    proc.terminate()


# ======================================================================================
# PLAYWRIGHT FIXTURES
# ======================================================================================
@pytest.fixture(scope="session")
def browser_context():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture
def page(browser_context: Browser):
    ctx = browser_context.new_context(viewport={"width": 1920, "height": 1080})
    p = ctx.new_page()
    yield p
    p.close()
    ctx.close()


# ======================================================================================
# PYTEST OPTIONS
# ======================================================================================
def pytest_addoption(parser):
    parser.addoption("--preserve-db", action="store_true")
    parser.addoption("--run-slow", action="store_true")


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--run-slow"):
        skip = pytest.mark.skip(reason="use --run-slow to run")
        for item in items:
            if "slow" in item.keywords:
                item.add_marker(skip)