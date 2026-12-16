# CI/CD with GitHub Actions

Small FastAPI project to practice testing, building an image and deploying to an existing ECS Fargate service.

## Repository layout

Copy both folders from the ZIP into the **root** of FDE-Learning:

```
FDE-Learning/
  .github/workflows/fde-cicd.yml
  fde-cicd-github-actions/
    app/main.py
    tests/test_main.py
    Dockerfile
    requirements.txt
    requirements-dev.txt
    README.md
    practice-notes.md
```

GitHub only detects workflow YAML under the repository-root `.github/workflows` directory. Do not put it inside the project folder. Merge the new workflow into any existing `.github/workflows` folder without removing other files.

## Run locally (Windows PowerShell)

From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://localhost:8000/docs, http://localhost:8000/health, and http://localhost:8000/add?a=5&b=3. Stop the server with Ctrl+C.

Docker Desktop must be running for this part:

```powershell
docker build -t fde-api:local .
docker run --rm -p 8000:8000 fde-api:local
```

## CI workflow

From the repository root (existing Git repository):

```powershell
git add fde-cicd-github-actions .github/workflows/fde-cicd.yml
git commit -m "Add GitHub Actions CI CD practice"
git push
```

Go to GitHub > Actions > FDE CI/CD Practice. The workflow runs on every push, including merges into main. The test job installs dependencies and runs pytest. The build job uses `needs: test`, so it runs only after tests succeed. It builds an image and calls its health endpoint. AWS deployment is skipped by default.

### Mini capstone: prove the failure gate

Use a temporary branch, not main:

```powershell
git switch -c ci-failure-demo
```

Change the expected result from `8` to `9` in `tests/test_main.py`. Run pytest locally; one test should fail. Commit and push the branch, then check the Actions tab: test should fail, build and deploy should be skipped. Restore the expected result to `8`, commit and push again. Confirm the test and build jobs pass. Keep your own screenshots or run URLs in practice-notes.md. Don't leave the broken change on main.

## Optional CD to AWS ECS

Requires an existing ECR repository and Fargate service (for example yesterday's setup), a compatible task definition/container listening on port 8000, an approved AWS account, and a GitHub OIDC IAM role. The workflow reuses the existing service, load balancer and scaling settings; it does not provision them. Enable only with authorization; AWS resources can cost money.

In GitHub Settings > Secrets and variables > Actions, create repository **variables**:

| Name | Value |
| --- | --- |
| AWS_REGION | Your actual AWS region |
| ECR_REPOSITORY | Existing ECR repository name |
| ECS_CLUSTER | Existing ECS cluster name |
| ECS_SERVICE | Existing ECS service name |
| ECS_CONTAINER | Container name from its task definition |
| ENABLE_AWS_DEPLOY | true (only after all prerequisites are ready) |

Add repository **secret** `AWS_ROLE_ARN` with the ARN of the approved IAM role. An ARN is an identifier, not a password; this secret is used to demonstrate the secrets context. Never commit access keys. Configure AWS OIDC trust to allow only `repo:dineshc911/FDE-Learning:ref:refs/heads/main` (adjust for your actual repo) with audience `sts.amazonaws.com`. The role needs scoped ECR push, ECS describe/register/update and iam:PassRole permissions for the task roles. Use your organization's approved IAM configuration.

When enabled, a push to main runs test, build, smoke test, then uploads the image artifact. The deploy job downloads that exact image, authenticates with short-lived AWS credentials, pushes to ECR tagged with the commit SHA, fetches the current task definition, replaces the image, and updates the ECS service. Check service stability, ALB health and the endpoint after deployment. Disable the flag when not practicing cloud deployment. No actual AWS deployment is included in this download.

For production, pin third-party action references to reviewed full commit SHAs and consider protected deployment environments, image scanning and rollback policies. This is a learning example.

References:
- https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- https://docs.github.com/en/actions/how-tos/deploy/deploy-to-third-party-platforms/amazon-elastic-container-service
- https://github.com/aws-actions/configure-aws-credentials
