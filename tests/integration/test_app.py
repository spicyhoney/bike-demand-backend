import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from fastapi.testclient import TestClient

from bike_demand.api import MAX_UPLOAD_BYTES, app
from bike_demand.scripts.cli import main

DATA = Path(__file__).resolve().parents[2] / "data"
DEMO = DATA / "demo.csv"
INVALID = DATA / "invalid.csv"


def test_cli_and_api_agree_on_the_demo_csv():
    runner = CliRunner()
    cli = runner.invoke(main, ["--input", str(DEMO)])
    assert cli.exit_code == 0, cli.output
    local = json.loads(cli.output)
    assert local["days"] == 12
    assert local["total_rentals"] == 17_401
    assert local["average_rentals"] == pytest.approx(17_401 / 12, abs=1e-9, rel=1e-9)
    clear_workdays = local["groups"][0]
    assert clear_workdays["days"] == 2
    assert clear_workdays["total_rentals"] == 4401
    assert clear_workdays["average_rentals"] == pytest.approx(2200.5, abs=1e-9, rel=1e-9)

    with TestClient(app) as client:
        with DEMO.open("rb") as stream:
            response = client.post("/predict", files={"file": (DEMO.name, stream, "text/csv")})
    assert response.status_code == 200
    assert response.json() == local


def test_cli_and_api_reject_negative_rentals():
    cli = CliRunner().invoke(main, ["--input", str(INVALID)])
    message = "Line 2: cnt must be a non-negative integer of at most 9 digits."
    assert cli.exit_code == 1
    assert message in cli.output

    with TestClient(app) as client:
        with INVALID.open("rb") as stream:
            response = client.post("/predict", files={"file": (INVALID.name, stream, "text/csv")})
    assert response.status_code == 422
    assert response.json() == {"detail": message}


def test_api_health_swagger_and_upload_limit():
    with TestClient(app) as client:
        assert client.get("/health").json() == {"status": "ok"}
        assert "Swagger UI" in client.get("/docs").text
        oversized = client.post("/predict", files={"file": ("large.csv", b"x" * (MAX_UPLOAD_BYTES + 1))})
    assert oversized.status_code == 413
