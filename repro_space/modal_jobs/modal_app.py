"""Modal wrappers around the authors' unchanged scripts.

Usage (from repo root):
  modal run modal_jobs/modal_app.py::smoke
  modal run modal_jobs/modal_app.py::run_cmd --cmd "python training.py configs/train_instruct_7b.json"
"""
import subprocess
import modal

app = modal.App("persona-vectors-repro")

image = (
    modal.Image.from_registry("nvidia/cuda:12.4.1-devel-ubuntu22.04", add_python="3.11")
    .apt_install("git", "unzip")
    .pip_install_from_requirements("requirements.txt")
    .pip_install("lm-eval==0.4.8")
    .add_local_dir(".", "/root/repo", ignore=[".git", "ckpt", "output", "results", "**/__pycache__"])
)

ckpt_vol = modal.Volume.from_name("pv-ckpt", create_if_missing=True)
out_vol = modal.Volume.from_name("pv-results", create_if_missing=True)
VOLUMES = {"/root/repo/ckpt": ckpt_vol, "/root/repo/results": out_vol}
SECRETS = [modal.Secret.from_name("huggingface-secret")]
try:
    modal.Secret.from_name("openai-secret").hydrate()
    SECRETS.append(modal.Secret.from_name("openai-secret"))
except modal.exception.NotFoundError:
    print("openai-secret not found; judge-based steps will fail until it is created")


@app.function(image=image, gpu="A100-80GB", volumes=VOLUMES, secrets=SECRETS, timeout=60 * 60 * 6)
def run_cmd(cmd: str):
    """Run any command from the repo root on one GPU, then persist volumes."""
    subprocess.run("cd /root/repo && unzip -qn dataset.zip", shell=True, check=True)
    subprocess.run(f"cd /root/repo && {cmd}", shell=True, check=True)
    ckpt_vol.commit()
    out_vol.commit()


@app.function(image=image, gpu="A100-80GB", timeout=600)
def smoke():
    import torch
    print(torch.__version__, torch.cuda.get_device_name(0))
