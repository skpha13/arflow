# arflow_ui

React + TypeScript frontend for the arflow FastAPI server.

## Setup

```sh
npm install
cp .env.example .env   # adjust VITE_API_BASE_URL if needed
npm run dev
```

The dev server runs on `http://localhost:5173`. The FastAPI app must be
running on `http://localhost:8000` (configurable via `VITE_API_BASE_URL`)
and must allow `http://localhost:5173` in `cors_allow_origins` in
`configs/app.yaml`.

## Layout

- **Timeseries Explorer** — main series with ACF / PACF correlograms.
  `Diff` applies one round of differencing on the backend `arima`
  processor's store; `Reset` restores the original series. The two
  correlograms re-render automatically.
- **Model Comparison** — three-column grid: ARIMA fit (manual `p, d, q`),
  Auto-ARIMA fit (search bounds), and a predictions overlay showing the
  held-out ground truth alongside whichever models have been fitted.

## Scripts

- `npm run dev` — start the Vite dev server
- `npm run build` — type-check and build for production
- `npm run preview` — preview the production build
- `npm run lint` — run the TypeScript type-checker
