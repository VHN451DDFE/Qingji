import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db.session import get_db
from app.main import app
from app.models import Base, User
from app.core.security import create_access_token


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    original_secret = settings.jwt_secret
    object.__setattr__(settings, "jwt_secret", "test-secret-value-with-at-least-32-bytes")

    def override_get_db():
        session = TestingSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    object.__setattr__(settings, "jwt_secret", original_secret)
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def auth_headers(client):
    from app.db.session import get_db

    session_generator = app.dependency_overrides[get_db]()
    session = next(session_generator)
    user = User(openid="user-a")
    session.add(user)
    session.commit()
    session.refresh(user)
    token, _ = create_access_token(user.id)
    session_generator.close()
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_headers(client):
    session_generator = app.dependency_overrides[get_db]()
    session = next(session_generator)
    user = User(openid="user-b")
    session.add(user)
    session.commit()
    session.refresh(user)
    token, _ = create_access_token(user.id)
    session_generator.close()
    return {"Authorization": f"Bearer {token}"}
