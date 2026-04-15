# QuantSaaS Deployment Guide

## Recommended production split

- `frontend/` -> Vercel
- `backend/` API -> Render or Railway
- `backend/` worker -> Render or Railway
- Postgres -> managed database
- Redis -> managed Redis / key-value service

This repository now includes:

- [render.yaml](../render.yaml) for a Render Blueprint
- [frontend/vercel.json](../frontend/vercel.json) for Vercel SPA routing
- [backend/.env.example](../backend/.env.example) and [frontend/.env.example](../frontend/.env.example)
- [scripts/e2e_smoke.py](../scripts/e2e_smoke.py) for post-deploy verification

## Vercel frontend

1. Import the repository into Vercel.
2. Set the project root directory to `frontend`.
3. Add `VITE_API_BASE_URL=https://your-api-domain/api`.
4. Deploy.

The included `frontend/vercel.json` rewrites all client-side routes back to `index.html`, which keeps React Router working after refreshes.

## Render backend + worker

1. In Render, create a new Blueprint from this repository.
2. Use [render.yaml](../render.yaml).
3. Provide a value for `FRONTEND_ORIGIN` during the initial setup.
4. After deployment, note the API URL and put it into Vercel as `VITE_API_BASE_URL`.

The Blueprint provisions:

- `quant-saas-api`
- `quant-saas-worker`
- `quant-saas-db`
- `quant-saas-redis`

## Railway alternative

If you prefer Railway over Render, keep the same split:

- Web service root directory: `backend`
- Worker service root directory: `backend`
- Frontend service root directory: `frontend`

Suggested backend start commands:

- API: `sh -c 'uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}'`
- Worker: `python -m app.tasks.worker_entry`

Suggested frontend configuration:

- Root directory: `frontend`
- Build command: `npm run build`
- Publish directory: `dist`
- Env var: `VITE_API_BASE_URL=https://your-api-domain/api`

## End-to-end smoke test

After deployment, run:

```bash
python3 scripts/e2e_smoke.py --base-url https://your-api-domain
```

By default the smoke test:

- checks `/api/health`
- checks `/api/templates`
- logs in with `demo / demo123456`
- reuses the first available strategy or creates one if needed
- submits an A-share backtest for `000001.SZ`
- polls until the task completes or fails
- confirms the task appears in backtest history
- validates the final report structure and prints a compact JSON summary

You can override values:

```bash
python3 scripts/e2e_smoke.py \
  --base-url https://your-api-domain \
  --symbol 600519.SH \
  --start-date 2024-01-02 \
  --end-date 2024-03-29
```

If you want to keep the full report payload as an artifact:

```bash
python3 scripts/e2e_smoke.py \
  --base-url https://your-api-domain \
  --report-out tmp/e2e-report.json
```
