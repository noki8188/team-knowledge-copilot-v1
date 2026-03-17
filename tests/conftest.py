import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "data" / "uploads"))
    monkeypatch.setenv("VECTOR_DIR", str(tmp_path / "data" / "vector"))
    monkeypatch.setenv("LLM_PROVIDER", "local")

    from app.config import settings

    settings.database_url = os.environ["DATABASE_URL"]
    settings.data_dir = os.environ["DATA_DIR"]
    settings.upload_dir = os.environ["UPLOAD_DIR"]
    settings.vector_dir = os.environ["VECTOR_DIR"]
    settings.llm_provider = os.environ["LLM_PROVIDER"]
    settings.ensure_dirs()

    from app import vector_store as vector_module

    vector_module.vector_store = vector_module.VectorStore()

    from sqlalchemy.orm import close_all_sessions

    from app.db import Base, engine
    from app.main import app

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with TestClient(app) as test_client:
        yield test_client

    close_all_sessions()
