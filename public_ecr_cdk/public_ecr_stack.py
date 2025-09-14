from typing import Optional
from constructs import Construct
import aws_cdk as cdk
from aws_cdk import (
    Stack,
    CfnOutput,
    aws_iam as iam,
    aws_ecr as ecr,  # L1s for ECR (includes Public repo)
)

class PublicEcrStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        repo_name: str = "api-gateway",
        registry_alias: Optional[str] = None,  # optional (for URI output)
        **kwargs
    ):
        super().__init__(scope, construct_id, **kwargs)

        # Minimal public repository (no RepositoryCatalogData)
        repo = ecr.CfnPublicRepository(
            self,
            "PublicRepo",
            repository_name=repo_name,
            tags=[cdk.CfnTag(key="project", value=repo_name)],
        )

        # Minimal CI push policy (attach to your CI user/role)
        iam.ManagedPolicy(
            self,
            "CiPushToPublicEcrPolicy",
            managed_policy_name=f"{repo_name}-public-ecr-push",
            statements=[
                iam.PolicyStatement(
                    sid="AuthForPublicEcr",
                    actions=["ecr-public:GetAuthorizationToken"],
                    resources=["*"],
                ),
                iam.PolicyStatement(
                    sid="PushPublicRepo",
                    actions=[
                        "ecr-public:BatchCheckLayerAvailability",
                        "ecr-public:CompleteLayerUpload",
                        "ecr-public:UploadLayerPart",
                        "ecr-public:InitiateLayerUpload",
                        "ecr-public:PutImage",
                        "ecr-public:DescribeImages",
                        "ecr-public:BatchGetImage",
                        "ecr-public:DescribeRepositories",
                    ],
                    resources=[repo.attr_arn],
                ),
            ],
        )

        # Safe outputs (available everywhere)
        CfnOutput(self, "PublicRepositoryArn", value=repo.attr_arn)
        CfnOutput(self, "PublicRepositoryName", value=repo_name)

        # If you know/provide your alias, output a ready-to-use URI
        if registry_alias:
            CfnOutput(
                self,
                "PublicRepositoryUri",
                value=f"public.ecr.aws/{registry_alias}/{repo_name}",
            )