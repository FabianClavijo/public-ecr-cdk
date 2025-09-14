#!/usr/bin/env python3
import aws_cdk as cdk
from public_ecr_cdk.public_ecr_stack import PublicEcrStack

app = cdk.App()

PublicEcrStack(
    app,
    "public-ecr",
    repo_name=app.node.try_get_context("repo") or "api-gateway",
    registry_alias=app.node.try_get_context("registryAlias"),  # optional
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1",
    ),
)

app.synth()
