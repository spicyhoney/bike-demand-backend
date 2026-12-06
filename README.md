# Bike Demand

An operations team at a bike-share system needs a rough baseline for staffing and fleet availability. This package compares observed daily rentals by weather and working-day status so the team can see which conditions correspond to higher demand and how many days support each estimate.

## Team

| Member | GitHub | Personally authored PR | Teammate review |
| --- | --- | --- | --- |
| 蔡維哲 | [spicyhoney](https://github.com/spicyhoney) | Pending | Pending |
| 辜振凱 | [kevinku-2000](https://github.com/kevinku-2000) | Pending | Pending |

Each student adds the links to their own substantive pull request and the review they wrote on their teammate's pull request. Each student also writes their section in [REFLECTION.md](REFLECTION.md).

## Data and behavior

The demonstration uses Hadi Fanaee-T's [Bike Sharing dataset](https://doi.org/10.24432/C5W894), UCI Machine Learning Repository (2013), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Download [the original archive](https://archive.ics.uci.edu/static/public/275/bike%2Bsharing%2Bdataset.zip) and extract `day.csv`. It records daily, system-wide Capital Bikeshare rentals in Washington, DC, during 2011–2012. Keep the downloaded file in `../datasets/day.csv` beside the two repos. The small versioned files in `data/` are synthetic.

| Column | Accepted values |
| --- | --- |
| `dteday` | A valid date in YYYY-MM-DD format. One row per date. |
| `workingday` | `1` for a working day and `0` for a weekend or holiday. |
| `weathersit` | `1` clear or partly cloudy, `2` mist or cloudy, `3` light rain or snow, `4` more severe conditions. |
| `cnt` | Non-negative integer, up to nine digits. Zero is valid. |

The processor sorts records by date, then groups by weather code and working-day status. It returns exact daily records, number of observed days, total rentals, and mean daily rentals. Groups with zero observed days have a null total and mean. Invalid input raises a `ValueError`; the API returns HTTP 422 with its message. The HTTP upload limit is 2 MiB.

## Local package and tests

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install ".[test]"
python -c "import sys; print(sys.executable)"
bike-demand --input data/demo.csv
python -m pytest
```

Run from this directory using a Python 3.12 shell, such as Ubuntu on Windows. `setup.cfg` declares the package's dependencies and installs the `bike-demand` command. The suite tests the processor, CLI and API and requires 60% coverage. The GitHub Actions workflow uses the same tests for pushes and PRs.

## Compose and Swagger

Start Docker Desktop, then run from this directory. Compose fetches the [frontend at v1.0.0](https://github.com/spicyhoney/bike-demand-frontend/tree/v1.0.0) from GitHub. To develop against a sibling frontend checkout, set `FRONTEND_CONTEXT=../frontend` in your local `.env`.

```sh
docker compose up --build
docker compose ps
```

Open [Streamlit](http://127.0.0.1:8501) and upload `day.csv` or `data/demo.csv`; then upload `data/invalid.csv` to see the validation error. Open [FastAPI /docs](http://127.0.0.1:8000/docs), expand `POST /predict`, choose **Try it out**, select the same file and click **Execute**. [GET /health](http://127.0.0.1:8000/health) checks readiness. To run the API independently in the active venv, use `uvicorn bike_demand.api:app --port 8000`.

The frontend makes a multipart HTTP request to `http://backend:8000/predict` using the Compose service name. FastAPI calls `src/bike_demand/process.py`, which the CLI also uses. The page displays the API's JSON.

## Compare local and Docker outputs

```bash
mkdir -p ../evidence
bike-demand --input data/demo.csv > ../evidence/local-1.json
bike-demand --input data/demo.csv > ../evidence/local-2.json
docker pull spicyhoney/bike-demand:0.2.0
docker run --rm -v "$(realpath data):/data:ro" spicyhoney/bike-demand:0.2.0 \
  --input /data/demo.csv > ../evidence/docker.json
python scripts/compare_outputs.py ../evidence/local-1.json ../evidence/local-2.json
python scripts/compare_outputs.py ../evidence/local-1.json ../evidence/docker.json
```

Agreement is exact for field names, types, dates, counts, nulls and list order. Derived averages use an absolute or relative tolerance of `1e-9` against the first output. The committed demo fixture is synthetic. For a local comparison with the UCI data, use `../datasets/day.csv` and mount its directory in place of `data/`.

## Release and assessment evidence

- [Frontend release v1.0.0](https://github.com/spicyhoney/bike-demand-frontend/releases/tag/v1.0.0)
- [Backend release v0.2.0](https://github.com/spicyhoney/bike-demand-backend/releases/tag/v0.2.0)
- [Backend source at v0.2.0](https://github.com/spicyhoney/bike-demand-backend/tree/v0.2.0)
- [GitHub Actions runs](https://github.com/spicyhoney/bike-demand-backend/actions/workflows/github_actions.yml)
- [Docker Hub image tags](https://hub.docker.com/r/spicyhoney/bike-demand/tags)

The tagged CI job uses the repository secret `DOCKERHUB_TOKEN` to push the image. If the Docker Hub account differs from the GitHub repository owner, set the repository variable `DOCKERHUB_USERNAME` as well. Use the release's exact Git commit and the matching image when capturing comparison evidence. See the [final presentation checklist](https://github.com/drweihungpan-lab/3R-teaching/blob/main/materials/assessment/final-presentation.md).
