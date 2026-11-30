# Deployment status and automation

The repository deploys to the public Hugging Face Docker Space:

https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

GitHub Actions workflow: `.github/workflows/deploy-huggingface-space.yml`

Every push to `main` runs the deployment workflow. It uses the repository Actions secret named `HF_TOKEN` to create the Space if necessary and upload the current repository contents. The token is never stored in this repository.

Deployment run is considered successful only when the upload step completes. The Hugging Face Docker build and runtime startup are separate platform steps and must also be checked.
