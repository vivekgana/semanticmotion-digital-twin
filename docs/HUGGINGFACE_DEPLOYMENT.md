# Hugging Face Gradio ZeroGPU deployment

The GitHub Actions workflow deploys to:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

## SDK and hardware
- SDK: Gradio.
- Hardware requested: `zero-a10g` (Hugging Face ZeroGPU).
- Entrypoint: `app.py`.
- Python: 3.11.
- The current app is CPU-oriented and does not yet execute GPU inference. GPU-backed functions can be added later with Hugging Face's ZeroGPU integration.

ZeroGPU Spaces require the Gradio SDK. A Docker SDK Space cannot use ZeroGPU.

## One-time setup
1. Create a Hugging Face user access token with **write** permission.
2. In GitHub repository Settings → Secrets and variables → Actions, add repository secret `HF_TOKEN`.
3. Push to `main` or run the deployment workflow manually.

## Automated behavior
- Every push to `main` starts a deployment.
- The workflow creates or confirms the Space as a Gradio Space, requests ZeroGPU hardware and uploads the app files.
- The root Dockerfile is intentionally excluded from the Hugging Face upload because the Space uses the Gradio SDK.
- The GitHub token is not used for Hugging Face. The HF write token is passed only as a GitHub Actions secret.

## Validation
A successful upload is not the same as a successful Space runtime. Check the Space runtime/build logs after the workflow completes. The app must reach RUNNING and respond at the Space URL.

## Security
Never place the Hugging Face token in source code, workflow YAML, README files, or commit history. Rotate it if exposed.
