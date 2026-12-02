# Hugging Face Gradio ZeroGPU deployment

The GitHub Actions workflow deploys to the existing Space:
https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

## Runtime and hardware
- SDK: Gradio.
- Hardware: preserve the existing ZeroGPU assignment in Hugging Face Space Settings; the workflow does not change hardware.
- Entrypoint: `app.py`.
- Python: `3.12.12`, currently listed by Hugging Face as a supported ZeroGPU Python version.
- Gradio: `6.33.0`, pinned through the Space `sdk_version` metadata so it matches the Gradio SDK runtime.
- Keep Gradio out of `requirements.txt`: Hugging Face installs the SDK-selected Gradio version itself, and a second conflicting version causes a build-resolution failure.
- The Hugging Face platform provides the `spaces` package for ZeroGPU. Do not pin `spaces` in `requirements.txt`.

## ZeroGPU startup handler
Hugging Face checks that a Gradio event handler is decorated with `@spaces.GPU`. This app registers `zerogpu_runtime_check` directly with a Gradio button click and decorates that exact handler with `@spaces.GPU(duration=5)`. The button is optional and is not invoked during startup. It requests a short-lived worker only when a user clicks it.

The `spaces` package is imported before Gradio. Gradio is supplied by the Space SDK; CI and local development install the matching `6.33.0` package explicitly. A local fallback decorator is used only when the package is not installed, so local development and unit tests can run outside Hugging Face.

## Deployment requirements
1. Keep the existing Space configured for ZeroGPU in Hugging Face Space Settings.
2. In GitHub repository Settings → Secrets and variables → Actions, add repository secret `HF_TOKEN` with write permission.
3. Push to `main` or run the deployment workflow manually.

## Automated behavior
- Pull requests run Python compilation, unit tests, app import and Gradio SSR compatibility checks.
- Pushes to `main` run the same checks, then upload the app to the existing Space.
- The workflow does not create a new Space, request CPU Basic hardware or change the existing hardware assignment.
- It captures pre-deployment runtime logs where available, uploads the application files, and waits for Hugging Face to report `RUNNING`.
- If the Space reports BUILD_ERROR, RUNTIME_ERROR or CONFIG_ERROR, the workflow prints the Hugging Face build/runtime logs and fails.
- After the runtime starts, the workflow requests the live Gradio `/config` endpoint and validates the app configuration.
- The root Dockerfile is intentionally excluded because the Space uses the Gradio SDK.
- The HF token is passed only as a GitHub Actions secret and is never written to the repository.

## Runtime troubleshooting
A successful GitHub upload is not considered a successful deployment. The deployment is complete only after the existing Space reports RUNNING and the live Gradio configuration endpoint responds successfully.

## Security
Never place the Hugging Face token in source code, workflow YAML, README files, or commit history.
