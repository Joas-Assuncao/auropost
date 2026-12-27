"""Backfill custom:db_user_id em contas Cognito antigas (one-shot).

Contas criadas antes do atributo `custom:db_user_id` existir (ou cujo
upsert falhou) ficam sem esse claim no id_token. O backend cai então no
fallback por `cognito_sub` em get_user_org_ids/MeUseCase, mas o ideal é
o claim estar presente desde o login. Este script percorre o User Pool
e seta o atributo para quem ainda não tem.

Usage:
    python -m scripts.backfill_db_user_id --stage dev [--env-file .env] [--dry-run]
    python -m scripts.backfill_db_user_id --stage prod --env-file .env.prod
"""
from __future__ import annotations

import argparse
import os

import boto3
from dotenv import load_dotenv

DB_USER_ID_ATTR = "custom:db_user_id"


def _load_env_file(path: str) -> None:
    load_dotenv(path, override=True)


def _iter_cognito_users(client, user_pool_id: str):
    paginator = client.get_paginator("list_users")
    for page in paginator.paginate(UserPoolId=user_pool_id):
        yield from page.get("Users", [])


def _get_attr(user: dict, name: str) -> str | None:
    for attr in user.get("Attributes", []):
        if attr.get("Name") == name:
            return attr.get("Value")
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill custom:db_user_id no Cognito")
    parser.add_argument("--stage", required=True, choices=["dev", "dev-2", "staging", "prod"])
    parser.add_argument("--env-file", default=".env")
    parser.add_argument("--region", default="sa-east-1")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    _load_env_file(args.env_file)

    # Import tardio: precisa do DATABASE_URL/COGNITO_USER_POOL_ID já carregados do .env
    from src.infra.database.models.legacy.user import User  # noqa: E402
    from src.infra.database.session import (  # noqa: E402
        init_session_factory,
        session_scope,
    )
    from src.shared.config.env import DATABASE_URL  # noqa: E402

    init_session_factory(DATABASE_URL)

    user_pool_id = os.environ.get("COGNITO_USER_POOL_ID", "")
    if not user_pool_id:
        raise SystemExit("COGNITO_USER_POOL_ID não definido no .env informado")

    cognito = boto3.client("cognito-idp", region_name=args.region)

    updated = 0
    skipped_has_attr = 0
    not_found = 0

    with session_scope() as session:
        for cognito_user in _iter_cognito_users(cognito, user_pool_id):
            if _get_attr(cognito_user, DB_USER_ID_ATTR):
                skipped_has_attr += 1
                continue

            cognito_sub = _get_attr(cognito_user, "sub")
            email = _get_attr(cognito_user, "email")
            if not cognito_sub:
                continue

            user = (
                session.query(User).filter(User.cognito_sub == cognito_sub).one_or_none()
            )
            if user is None and email:
                user = session.query(User).filter(User.email == email).one_or_none()

            if user is None:
                not_found += 1
                print(f"  ✗ sem User correspondente: cognito_sub={cognito_sub} email={email}")
                continue

            print(f"  ✓ {email or cognito_sub} -> db_user_id={user.id}")
            if not args.dry_run:
                cognito.admin_update_user_attributes(
                    UserPoolId=user_pool_id,
                    Username=cognito_user["Username"],
                    UserAttributes=[{"Name": DB_USER_ID_ATTR, "Value": str(user.id)}],
                )
            updated += 1

    mode = "DRY-RUN" if args.dry_run else "APLICADO"
    print(
        f"\n[{mode}] stage={args.stage} "
        f"atualizados={updated} já-tinham-attr={skipped_has_attr} sem-correspondencia={not_found}"
    )


if __name__ == "__main__":
    main()
