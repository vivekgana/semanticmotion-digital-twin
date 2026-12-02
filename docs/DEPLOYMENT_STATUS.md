# Deployment status and automation

The deployed Space is:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

GitHub Actions workflow: `.github/workflows/deploy-huggingface-space.yml`

The Space's existing ZeroGPU hardware assignment must remain unchanged. The workflow does not attempt to change hardware or create another Space.

Every push to `main` runs pre-deployment compilation, unit tests, app import and Gradio SSR compatibility checks. Deployment captures previous runtime logs where available, uploads the app, waits for the Hugging Face runtime to report RUNNING, checks the live Gradio `/config` endpoint, and prints build/runtime logs if startup fails.

A successful file upload alone is not treated as a successful deployment.
