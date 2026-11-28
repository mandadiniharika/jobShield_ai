# JobShield AI - Final Verification Checklist

## Backend
- Flask API syntax checked
- Regression tests for fee negation, sensitive-data context, and risk logic
- Session authentication retained
- Credentialed CORS includes localhost:3000, 127.0.0.1:3000, localhost:5173, 127.0.0.1:5173, localhost:4173, 127.0.0.1:4173

## Frontend
- Axios uses `withCredentials: true`
- Login, session check, analysis, history and analytics use the same API client
- Analytics Dashboard included
- `npm start` alias added for Vite

## Important
- Prefer `localhost` consistently in the browser and API during development (the default API URL is now `http://localhost:5000/api`).
- After changing backend CORS, restart the backend.
- After changing frontend code, restart the Vite dev server if necessary.
