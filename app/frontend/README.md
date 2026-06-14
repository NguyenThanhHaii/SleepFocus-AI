# SleepFocus-AI Frontend

React/Vite frontend for the SleepFocus-AI deployable backend API.

## Run Backend First

From the project root:

```powershell
conda activate sleepfocus-ai
uvicorn app.backend.main:app --reload --host 127.0.0.1 --port 8000
```

## Run Frontend

```powershell
cd app/frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

## Environment

Create `.env` from `.env.example` when needed:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## UI Behavior

- Vietnamese interface by default.
- English toggle is available.
- The form is empty on first load.
- The user can fill sample data or clear all inputs.
- Only three fields are required: sleep duration, exercise day, and stress score.
- Optional fields improve input quality but can be left blank.
- Sidebar navigation scrolls to each dashboard section.
- `/predict` and `/explain` are called automatically after submitting the form.

## Safety

SleepFocus-AI is an educational research prototype. It is not intended for medical diagnosis, clinical decision-making, or replacing healthcare professionals.
