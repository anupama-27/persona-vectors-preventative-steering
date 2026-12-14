FROM nvidia/cuda:12.4.1-devel-ubuntu22.04
# Same base image and pins as the Modal image in modal_jobs/modal_app.py (Python 3.11)
RUN apt-get update && apt-get install -y git unzip python3.11 python3.11-venv python3-pip && rm -rf /var/lib/apt/lists/*
WORKDIR /root/repo
COPY requirements.txt .
RUN python3.11 -m pip install -r requirements.txt && python3.11 -m pip install lm-eval==0.4.8
# Authors' code: https://github.com/safety-research/persona_vectors @ b8e0f04 (Apache-2.0), unchanged.
# Copy it plus modal_jobs/ into /root/repo, then run the commands in run.sh.
