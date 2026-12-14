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

Projects and project status, materials and inventory, material wastage, stock in/out, BOMs, MRP, purchase requisitions, tasks, procurement, equipment, accounts, vendors, assets, maintenance reports, and attendance use the authenticated API and company-scoped database records.

The Highway Delivery workspace adds a project-linked contract BOQ, Measurement Book register, quality/test register, and RA bill register. **PAVER BLOCK** is available as a standalone operation. It captures block type/design, approved layer and road-work references, work stage, quantity in sq.ft or sq.m, user-entered rates, and a wastage allowance. The server converts area and calculates the paver, base-preparation, laying, and total BOQ amounts. Rates are not market-price recommendations; estimates exclude taxes and costs not entered. The procedure and specification checklist are planning guidance, not official NHAI forms or acceptance criteria. Confirm each contract's BOQ, approved drawings, specification, approval chain, and billing rules before use.

Measurement entries must reference an active BOQ item, use its contract rate, and stay within the awarded quantity. RA bill net amounts are calculated and validated by the server. Four editable highway quick-start examples are available; they are saved only after a user reviews and submits the form.

Dashboard summaries and project portfolio reports are derived from saved company records; the project report can be exported as CSV.

## Role-based access

The sign-in screen offers Admin / Owner only. Accounts cannot select their permissions during registration: a company owner creates the initial Admin / Owner account, then issues role-specific invitations from **Invite team**. Manager and Labour roles and invitation workflows remain available in the backend, but their login choices are not shown in the sign-in screen. Invite codes are single-active-code per company; generating another replaces the previous code. Share codes only with the intended teammate. Older unprefixed invitation codes continue to create Manager accounts, and existing `owner` / `member` accounts are treated as Admin / Owner and Manager.

Admins / Owners can manage the full company workspace and issue Manager or Labour invitations. Managers can work with company projects, operations, and reports but cannot issue invitations. Labour accounts see only tasks assigned to them and their own attendance; they can submit attendance only for a project on one of their assigned tasks. Admin / Owner and Manager users assign a Labour account when creating a task. These restrictions are enforced by the API as well as the interface.

## Production deployment

Use PostgreSQL and HTTPS for a hosted deployment. Set `APP_ENV=production`, set a unique `SECRET_KEY`, and set `DATABASE_URL` to a PostgreSQL connection URL before starting the app. Production startup refuses to run without `SECRET_KEY`; session cookies are marked secure in production. Do not commit secrets or the `instance` directory.

This is an initial backend foundation. Before exposing it to customers, add operational safeguards such as rate limiting, account recovery, database migrations, backups, and a production deployment configuration.

Records previously saved by opening the old HTML file directly in a browser are not automatically imported into the server database.

## Render preview deployment

The root `render.yaml` defines a free Render web service and PostgreSQL database for previewing the app. In the Render Dashboard, choose **New + > Blueprint**, connect this GitHub repository, and apply the Blueprint. Render generates the production secret and connects the app to its database.

This free configuration is for testing only: free web services can spin down when idle, and free PostgreSQL databases expire after 30 days. Do not store live customer data on this preview. For production, select paid plans and configure backups before launch.
