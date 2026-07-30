import os
import sys
from pathlib import Path

# Disable TensorFlow in transformers before any ML imports in tests
os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TF", "0")

_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import json

from backend.app.database import Base, get_db
from backend.app.main import app
from backend.app import models, schemas, crud
from backend.app.services.embedding_service import embedding_service

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()

    # Seed the database
    from backend.app.services.evaluation_service import SEED_RECORDS
    for seed in SEED_RECORDS:
        emb = embedding_service.get_embedding(seed["full_text"])
        emb_json = json.dumps(emb)
        db_record = models.ProtectedRecord(
            title=seed["title"],
            full_text=seed["full_text"],
            category=seed["category"],
            sensitivity=seed["sensitivity"],
            lineage_tag=seed["lineage_tag"],
            embedding_json=emb_json
        )
        session.add(db_record)
    session.commit()

    yield session

    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    from fastapi.testclient import TestClient
    
    # Dependency override
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
