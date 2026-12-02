# Deployment status and automation

The production CPU deployment target is the public Hugging Face Gradio Space:

https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin-cpu

The original paid Space is preserved at:

https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

Hugging Face returned HTTP 402 when the workflow attempted to downgrade the original Space to CPU Basic and stated that a Pro subscription is required. The deployment therefore uses a separate CPU Basic Space, without changing the original Space or purchasing paid hardware.

GitHub Actions workflow: `.github/workflows/deploy-huggingface-space.yml`

Every push to `main` runs pre-deployment compilation, unit tests and an application startup/import smoke test. Deployment creates/uses the CPU Basic Space, uploads the application, waits for the Hugging Face runtime to report RUNNING, verifies CPU Basic hardware, and checks the live Gradio `/config` endpoint. Build and runtime logs are printed when startup fails.

A successful file upload alone is not treated as a successful deployment.
