# Local setup

Requirements: Node.js 20.19+ or 22.12+, npm. From the workspace root (`aws/`):

```sh
npm --prefix frontend install
npm run dev
```

The root `package.json` forwards `dev`, `build`, `lint`, and `preview` commands to `frontend/`. Open the URL Vite prints (normally `http://localhost:5173`). Keep the terminal open while using the app; stop it with Ctrl+C. If Vite says another process already owns port 5173, first open `http://localhost:5173` in your browser. If the page loads, the app is already running; otherwise stop the older Vite process from its original terminal before starting again. The local provider requires no AWS or backend credentials. Production compilation: `npm run build`; lint: `npm run lint`; preview: `npm run preview`. Optional backend client settings are `VITE_USE_MOCKS=false` and `VITE_API_BASE_URL=http://localhost:8000/api/v1`. The FastAPI backend is not included here, so leave mock mode enabled for local use.
