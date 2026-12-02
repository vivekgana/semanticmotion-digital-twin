# Hugging Face Gradio CPU Basic deployment

The GitHub Actions workflow deploys to:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

## SDK and hardware
- SDK: Gradio.
- Hardware: `cpu-basic`.
- Entrypoint: `app.py`.
- Python: 3.11.
- The current application is CPU-oriented and does not execute GPU inference. ZeroGPU is intentionally not requested.

## Deployment requirements
1. Create a Hugging Face user access token with **write** permission.
2. In GitHub repository Settings → Secrets and variables → Actions, add repository secret `HF_TOKEN`.
3. Push to `main` or run the deployment workflow manually.

## Automated behavior
- Every push to `main` starts the deployment workflow.
- The workflow first installs the application requirements, compiles Python modules, runs tests and imports the Gradio app.
- It creates or confirms the public Space as a Gradio Space on CPU Basic hardware.
- It explicitly requests `cpu-basic` and uploads the application files.
- The workflow waits for the Hugging Face runtime to report `RUNNING`.
- It then requests the live Gradio `/config` endpoint and validates the returned app configuration.
- If the Space reports BUILD_ERROR, RUNTIME_ERROR or CONFIG_ERROR, the workflow prints the corresponding Hugging Face logs and fails.
- The root Dockerfile is intentionally excluded because the Space uses the Gradio SDK.
- The HF token is passed only as a GitHub Actions secret and is never written to the repository.

## Runtime troubleshooting
A successful GitHub upload is not considered a successful deployment. The deployment is complete only after the Hugging Face Space reports RUNNING and the live Gradio configuration endpoint responds successfully. The workflow emits Hugging Face build/run logs when it detects a deployment error.

## Security
Never place the Hugging Face token in source code, workflow YAML, README files, or commit history. Rotate it if exposed.
