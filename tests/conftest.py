"""Start the API on a free port with a throwaway database; tests talk to it over real HTTP."""
import os
import socket
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def db_path(tmp_path_factory) -> Path:
    return tmp_path_factory.mktemp("db") / "listings.db"


@pytest.fixture(scope="session")
def base_url(db_path):
    port = _free_port()
    env = dict(os.environ, DB_PATH=str(db_path))
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--port", str(port), "--log-level", "warning"],
                            cwd=ROOT / "src", env=env)
    url = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            if requests.get(f"{url}/health", timeout=0.5).ok:
                break
        except requests.ConnectionError:
            time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("API did not start")
    yield url
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture
def sql(db_path):
    """Run a SQL query against the service's database to validate results."""
    def run(query: str, params: tuple = ()):
        with sqlite3.connect(db_path) as con:
            return con.execute(query, params).fetchall()
    return run
