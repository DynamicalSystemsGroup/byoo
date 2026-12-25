# The Linux check rig (PM4, 24 Dec 2026): python 3.12 and uv on Debian, like the CI runner's job, run as an
# ordinary user. Built by ci-linux.sh. procps: the runner image has ps, which tests use (PM5). Local only: nothing is pushed anywhere.
FROM python:3.12-slim
RUN apt-get update \
 && apt-get install --yes --no-install-recommends git ca-certificates procps \
 && rm -rf /var/lib/apt/lists/* \
 && pip install --no-cache-dir uv
ENV UV_PROJECT_ENVIRONMENT=/opt/ci/venv UV_CACHE_DIR=/opt/ci/uvcache UV_LINK_MODE=copy HOME=/opt/ci/home
RUN git config --system --add safe.directory '*'
