# RRR Construction ERP

## Run locally on Windows

From the project folder in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000), create an account, and add inventory before recording stock movements. The local SQLite database is created at `instance/construction_erp.db` and is excluded from Git.

The frontend is `project.html`; run `app.py` to serve it and its API. `Untitled-3.py` is an older HTML copy, not the backend.

## Connected operations

Projects and project status, materials and inventory, material wastage, stock in/out, BOMs, MRP, purchase requisitions, tasks, procurement, equipment, accounts, vendors, assets, maintenance reports, and attendance use the authenticated API and company-scoped database records. Dashboard summaries and project portfolio reports are derived from saved company records; the project report can be exported as CSV.

Company owners can generate a teammate invitation from **Invite team**. Teammates choose **Create account** and enter that code to join the same company workspace.

## Production deployment

Use PostgreSQL and HTTPS for a hosted deployment. Set `APP_ENV=production`, set a unique `SECRET_KEY`, and set `DATABASE_URL` to a PostgreSQL connection URL before starting the app. Production startup refuses to run without `SECRET_KEY`; session cookies are marked secure in production. Do not commit secrets or the `instance` directory.

This is an initial backend foundation. Before exposing it to customers, add operational safeguards such as rate limiting, account recovery, database migrations, backups, and a production deployment configuration.

Records previously saved by opening the old HTML file directly in a browser are not automatically imported into the server database.

## Render preview deployment

The root `render.yaml` defines a free Render web service and PostgreSQL database for previewing the app. In the Render Dashboard, choose **New + > Blueprint**, connect this GitHub repository, and apply the Blueprint. Render generates the production secret and connects the app to its database.

This free configuration is for testing only: free web services can spin down when idle, and free PostgreSQL databases expire after 30 days. Do not store live customer data on this preview. For production, select paid plans and configure backups before launch.
