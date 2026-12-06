# Bike Demand v0.2.0 comparison evidence

The committed synthetic input is [data/demo.csv](../data/demo.csv). Two runs used the installed package in a Python 3.12.3 venv. One run used the official release tag pulled from Docker Hub. See [comparisons.txt](comparisons.txt) for the exact commit, input hash, image digest, environment versions and matching output hashes.

The commands were:

```bash
bike-demand --input data/demo.csv > local-1.json
bike-demand --input data/demo.csv > local-2.json
docker pull --platform linux/amd64 spicyhoney/bike-demand:0.2.0
docker run --rm -v "$(realpath data):/data:ro" spicyhoney/bike-demand:0.2.0 --input /data/demo.csv > docker.json
python scripts/compare_outputs.py local-1.json local-2.json
python scripts/compare_outputs.py local-1.json docker.json
```

The [tagged GitHub Actions run](https://github.com/spicyhoney/bike-demand-backend/actions/runs/47638485267) passed pytest. The tagged GitHub Actions run published the captured image, which was then pulled back from Docker Hub.
