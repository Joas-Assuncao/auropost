#!/usr/bin/env python3
"""Seed AWS SSM Parameter Store with secrets from a .env file.

Usage:
    python scripts/seed_ssm_secrets.py --stage dev [--env-file .env]
    python scripts/seed_ssm_secrets.py --stage prod [--env-file .env.prod]

The script is idempotent — existing parameters are overwritten.
All parameters are stored as SecureString using the default AWS-managed KMS key.

SSM path structure: /auropost/{stage}/{group}/{name-kebab}
"""
from __future__ import annotations

import argparse
import os

import boto3

_SECRETS: list[tuple[str, str, str]] = [
    # (group, ssm-name, env-var-name)
    ("crypto", "token-encryption-key", "TOKEN_ENCRYPTION_KEY"),
    ("crypto", "oauth-state-secret", "OAUTH_STATE_SECRET"),
    ("oauth", "meta-client-id", "META_CLIENT_ID"),
    ("oauth", "meta-client-secret", "META_CLIENT_SECRET"),
    ("oauth", "instagram-client-id", "INSTAGRAM_CLIENT_ID"),
    ("oauth", "instagram-client-secret", "INSTAGRAM_CLIENT_SECRET"),
    ("oauth", "linkedin-client-id", "LINKEDIN_CLIENT_ID"),
    ("oauth", "linkedin-client-secret", "LINKEDIN_CLIENT_SECRET"),
    ("oauth", "twitter-client-id", "TWITTER_CLIENT_ID"),
    ("oauth", "twitter-client-secret", "TWITTER_CLIENT_SECRET"),
    ("llm", "openai-api-key", "OPENAI_API_KEY"),
    ("llm", "anthropic-api-key", "ANTHROPIC_API_KEY"),
    ("llm", "gemini-api-key", "GEMINI_API_KEY"),
    ("llm", "grok-api-key", "GROK_API_KEY"),
    ("llm", "hf-api-key", "HF_API_KEY"),
    ("llm", "hf-api-secret", "HF_API_SECRET"),
    ("stripe", "secret-key", "STRIPE_SECRET_KEY"),
    ("stripe", "publishable-key", "STRIPE_PUBLISHABLE_KEY"),
    ("stripe", "webhook-secret", "STRIPE_WEBHOOK_SECRET"),
    ("resend", "api-key", "RESEND_API_KEY"),
]


def _load_env_file(path: str) -> dict[str, str]:
    env: dict[str, str] = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            env[key.strip()] = val.strip().strip('"').strip("'")
    return env


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed SSM secrets from .env file")
    parser.add_argument("--stage", required=True, choices=["dev", "dev-2", "staging", "prod"])
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--region", default="sa-east-1")
    args = parser.parse_args()

    env_values = _load_env_file(args.env_file)

    ssm = boto3.client("ssm", region_name=args.region)
    missing: list[str] = []
    seeded = 0

    for group, name, env_var in _SECRETS:
        value = env_values.get(env_var) or os.environ.get(env_var, "")
        if not value:
            missing.append(env_var)
            continue
        path = f"/auropost/{args.stage}/{group}/{name}"
        ssm.put_parameter(
            Name=path,
            Value=value,
            Type="SecureString",
            Overwrite=True,
        )
        print(f"  ✓ {path}")
        seeded += 1

    print(f"\nSeeded {seeded}/{len(_SECRETS)} secrets to SSM (stage={args.stage})")

    if missing:
        print(f"\nMissing values for: {', '.join(missing)}")
        print("Set these in your .env file or as environment variables before running.")


if __name__ == "__main__":
    main()
