# AWS CDK – Public ECR Repository (Python)

Small **Infrastructure as Code** project using **AWS CDK v2 (Python)** that creates a **public Amazon ECR repository** ready to receive Docker images from your CI/CD. It also provisions a **minimal IAM managed policy** for pushing images (attach it to your pipeline user/role) and exposes helpful stack outputs.

## What it deploys

* **ECR Public Repository**: `api-gateway` (or a name you pass via context).
* **IAM Managed Policy** with minimal push permissions:

  * `ecr-public:GetAuthorizationToken`
  * layer uploads (`Initiate/Upload/CompleteLayerUpload`)
  * `PutImage`, `DescribeImages`, etc.
* **Outputs**:

  * Repository ARN
  * Repository name
  * Public URI (if you provide `registryAlias`)

> Uses L1 `aws_ecr.CfnPublicRepository` for explicit control and to avoid optional catalog fields that can fail validation.

## CDK context parameters

* `account`: AWS account ID (required for `env`).
* `region`: AWS region (default `us-east-1`).
* `repo`: repository name (default `api-gateway`).
* `registryAlias`: **public registry alias** (optional, only used to print `PublicRepositoryUri`).

## Quick start

```bash
# 1) Environment
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2) Bootstrap (once per account/region)
cdk bootstrap aws://<ACCOUNT>/<REGION>

# 3) Deploy
cdk deploy \
  -c account=<ACCOUNT_ID> \
  -c region=us-east-1 \
  -c repo=api-gateway \
  -c registryAlias=<your-public-alias>   # e.g., j9v6c6g9
```

Expected outputs:

* `PublicRepositoryArn = arn:aws:ecr-public::<account>:repository/<repo>`
* `PublicRepositoryName = <repo>`
* `PublicRepositoryUri = public.ecr.aws/<alias>/<repo>` (if `registryAlias` is provided)

## CI/CD push (ECR Public)

```bash
aws ecr-public get-login-password --region us-east-1 \
  | docker login --username AWS --password-stdin public.ecr.aws

docker build -t <repo>:<tag> .
docker tag <repo>:<tag> public.ecr.aws/<alias>/<repo>:<tag>
docker push public.ecr.aws/<alias>/<repo>:<tag>
```

> Attach the **managed policy** from this stack to your CI user/role so the push succeeds.

## Cleanup

```bash
cdk destroy
```

## Project structure

* `app.py`: initializes the CDK app and passes context/env.
* `public_ecr_cdk/public_ecr_stack.py`: defines the public repo, IAM policy, and outputs.

## Infraestructure visualization

![consoleOut](assets/succesfully-deployed-public-ecr.png)
\- Console print of deployed resources.