# Deployment status and automation

The repository deploys to the public Hugging Face Gradio Space:

https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

GitHub Actions workflow: `.github/workflows/deploy-huggingface-space.yml`

Every push to `main` runs pre-deployment compilation, unit tests and an application startup/import smoke test. Deployment configures CPU Basic hardware, uploads the current application and verifies the live Hugging Face runtime and Gradio `/config` endpoint. Build and runtime logs are printed when startup fails.

A successful file upload alone is not treated as a successful deployment.
