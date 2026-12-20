# Healthcare API Console

A minimal React, TypeScript, and Vite frontend for manually exercising the
Healthcare API.

See the [root README](../README.md) for the full endpoint list, error envelope,
setup commands, and soft-versus-strict RBAC design.

## Requirements

- Node.js 20.19+ (or 22.12+)
- npm
- The Django backend running at `http://127.0.0.1:8000`

## Run locally

From this directory:

```cmd
npm install
npm run dev
```

Open `http://127.0.0.1:5173`. Vite proxies `/api` requests to the backend, so
local development does not require CORS configuration in Django.

To build and serve the production bundle locally:

```cmd
npm run build
npm run preview
```

## API console

- **Auth:** register and sign in. Access tokens are kept in the current browser
  session; an expired access token is refreshed once and the original request is
  retried. Sign out clears the local tokens. The backend does not currently
  revoke refresh tokens on logout.
- **Patients:** create, list your own records, edit with `PUT`, and delete.
  Patient access remains scoped to the creator, including for admins.
- **Doctors:** all authenticated users can read the shared directory. By
  default, creators manage their own doctor records and staff can manage
  unowned records. Set `RBAC_STRICT_DOCTORS=True` to require an admin role for
  doctor writes.
- **Care teams:** assign doctors to your patients, list assignments, view a
  patient's doctors, and unmap an assignment. Mapping access is scoped to
  patient ownership; a duplicate assignment is shown as a `409` conflict.

API validation and authorization errors are shown with their status, message,
and response details.

## Demo administrator

First seed the local admin in the backend:

```powershell
Set-Location ..\backend
.\.venv\Scripts\python.exe manage.py seed_demo_admin
```

The local demo credentials are:

- **Email:** `demo.admin@example.test`
- **Password:** `DemoAdmin123!`

Return to `frontend`, click **Fill Demo Admin** on the sign-in form, then sign
in. The helper uses those defaults; optional `VITE_DEMO_ADMIN_EMAIL` and
`VITE_DEMO_ADMIN_PASSWORD` values in an ignored `.env.local` can align it with
overridden backend demo credentials. To use the frontend defaults file:

```powershell
Copy-Item .env.example .env.local
```

The backend seed command uses `DEMO_ADMIN_EMAIL`, `DEMO_ADMIN_PASSWORD`, and
`DEMO_ADMIN_NAME`.

The signed-in header displays the API-reported role. The demo password is for
local evaluation only; the seed command refuses its default when `DEBUG=False`.
