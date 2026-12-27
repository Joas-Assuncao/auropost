# AuroPost

AI content platform for social media: plan, generate, approve, schedule and publish. Live at [auropost.com](https://auropost.com).

Built by [Joás Assunção](https://github.com/Joas-Assuncao) and Romeo Lacerda.

> This is a clean snapshot of a private production repository, published for code review. Commit history, internal docs and infrastructure identifiers were left out. Some comments and specs are in Portuguese.

## Where to look

| Topic | Path |
| --- | --- |
| LLM provider layer and prompts | `backend/src/infra/gateways/ai` |
| Image generation: several providers with fallback and reference images | `backend/src/infra/gateways/image` |
| Async workers (text, images, publishing, insights) | `backend/src/application/workers` |
| Similar content search with embeddings and pgvector | `backend/src/infra/database/queries/content_similarity.py` |
| Auth and session refresh with Cognito | `backend/src/application/usecases/auth` |
| Instagram and LinkedIn integrations | `backend/src/infra/gateways/social` |
| Stripe billing | `backend/src/infra/gateways/payments` |
| React app | `frontend/src` |
| Landing page (Next.js) | `landing-page` |
| Feature specs written before the code | `specs` |
| Architecture notes | `docs/software-architecture.md` |

## Stack

- **Backend:** Python 3.12 on AWS Lambda, API Gateway, Serverless Framework
- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query and Router
- **Data:** PostgreSQL (Neon) with pgvector
- **Auth:** AWS Cognito (email and Google)
- **CI/CD:** GitHub Actions
- **Tests:** Pytest and Vitest

## Run the tests

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
pytest

cd ../frontend
npm install
npx vitest run
```

## License

All rights reserved. Published for review only.
