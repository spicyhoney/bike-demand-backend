"""Expose the same CSV analysis over HTTP."""

from io import BytesIO, TextIOWrapper

from fastapi import FastAPI, HTTPException, UploadFile

from bike_demand import __version__
from bike_demand.process import Analysis, analyze_rentals

MAX_UPLOAD_BYTES = 2 * 1024 * 1024

app = FastAPI(
    title="Bike Demand API",
    version=__version__,
    description="Compare average daily bike rentals by weather and working day.",
)


@app.get("/health", summary="Check API readiness")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/predict",
    summary="Analyze a daily bike-rental CSV",
    responses={422: {"description": "CSV validation failed"}, 413: {"description": "File too large"}},
)
def predict(file: UploadFile) -> Analysis:
    """Upload a UTF-8 CSV with dteday, workingday, weathersit, and cnt columns."""
    content = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Upload a CSV of 2 MiB or less.")

    try:
        with TextIOWrapper(BytesIO(content), encoding="utf-8-sig", newline="") as stream:
            return analyze_rentals(stream)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
