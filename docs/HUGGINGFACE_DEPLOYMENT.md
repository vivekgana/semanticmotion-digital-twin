# Hugging Face Space deployment

The GitHub Actions workflow at `.github/workflows/deploy-huggingface-space.yml` creates the Space if it does not exist and uploads the repository to:

https://huggingface.co/spaces/vivekgana/semanticmotion-digital-twin

## One-time setup

1. Create a Hugging Face user access token with **write** permission at https://huggingface.co/settings/tokens.
2. In GitHub, open https://github.com/vivekgana/semanticmotion-digital-twin/settings/secrets/actions.
3. Add a repository secret named `HF_TOKEN` and paste the token value there. Do not commit the token or paste it into chat.
4. Merge the pull request containing this workflow into `main`, or run the workflow manually after it is present on `main`.

## Behavior

- On every push to `main`, GitHub Actions creates the Docker Space if needed and uploads the project.
- The Space is created as **public** to match the shareable destination URL.
- The workflow uses a Hugging Face write token only as a GitHub Actions secret.
- Deployment success means the repository upload completed; Hugging Face may still need time to build the Docker image and start the Space.
- If the Space already exists with incompatible settings, verify its SDK is Docker before rerunning.

## Security

Never place the Hugging Face token in source code, workflow YAML, README files, or commit history. Rotate the token if it is accidentally exposed.
