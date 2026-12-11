import unittest

from app import create_app, db, normalize_database_url


class BackendApiTests(unittest.TestCase):
    def test_postgres_urls_use_psycopg_driver(self):
        for scheme in ("postgres://", "postgresql://"):
            with self.subTest(scheme=scheme):
                self.assertEqual(
                    normalize_database_url(scheme + "user:pass@host/db"),
                    "postgresql+psycopg://user:pass@host/db",
                )
        self.assertEqual(
            normalize_database_url("sqlite:///app.db"),
            "sqlite:///app.db",
        )

    def setUp(self):
        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret-key",
                "SQLALCHEMY_DATABASE_URI": "sqlite://",
                "SQLALCHEMY_ENGINE_OPTIONS": {},
            }
        )
        self.context = self.app.app_context()
        self.context.push()
        db.drop_all()
        db.create_all()
        self.client = self.app.test_client()
        self.csrf = self.client.get("/api/session").get_json()["csrfToken"]

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
        self.context.pop()

    def post_json(self, path, payload):
        response = self.client.post(
            path,
            json=payload,
            headers={"X-CSRF-Token": self.csrf},
        )
        if response.is_json:
            data = response.get_json()
            if data.get("csrfToken"):
                self.csrf = data["csrfToken"]
        return response

    def register(self, email, company="Acme Construction"):
        return self.post_json(
            "/api/auth/register",
            {
                "name": "Test User",
                "email": email,
                "password": "a-secure-test-password",
                "companyName": company,
            },
        )

    def test_records_are_persisted_and_isolated_by_company(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        add_material = self.post_json(
            "/api/inventory",
            {
                "material": "Cement",
                "category": "Cement",
                "unit": "Bags",
                "quantity": 20,
            },
        )
        self.assertEqual(add_material.status_code, 201)
        stock_in = self.post_json(
            "/api/records/stock",
            {
                "type": "Stock In",
                "material": "Cement",
                "quantity": "10",
                "unit": "Bags",
                "location": "Store",
                "date": "2026-12-11",
            },
        )
        self.assertEqual(stock_in.status_code, 201)
        self.assertEqual(stock_in.get_json()["inventory"]["available"], 30)

        self.assertEqual(self.register("other@example.com", "Other Build").status_code, 201)
        data = self.client.get("/api/data").get_json()
        self.assertEqual(data["inventory"], [])
        self.assertEqual(data["records"]["stock"], [])

    def test_stock_out_cannot_exceed_available_inventory(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        self.post_json(
            "/api/inventory",
            {
                "material": "Cement",
                "category": "Cement",
                "unit": "Bags",
                "quantity": 5,
            },
        )
        response = self.post_json(
            "/api/records/stock",
            {
                "type": "Stock Out",
                "material": "Cement",
                "quantity": "6",
                "unit": "Bags",
                "location": "Store",
                "date": "2026-12-11",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("available stock", response.get_json()["error"])
        self.assertEqual(self.client.get("/api/data").get_json()["records"]["stock"], [])

    def test_project_status_updates_are_persisted(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        created = self.post_json(
            "/api/records/project",
            {
                "name": "Warehouse",
                "client": "Test Client",
                "type": "Residential",
                "location": "Test City",
                "budget": "1000",
                "startDate": "2026-12-11",
                "status": "In Progress",
                "progress": "40%",
            },
        )
        self.assertEqual(created.status_code, 201)
        record_id = created.get_json()["record"]["recordId"]
        response = self.client.put(
            f"/api/records/projects/{record_id}",
            json={"status": "Completed", "progress": 40, "startDate": "2026-12-12"},
            headers={"X-CSRF-Token": self.csrf},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["record"]["progress"], "100%")
        persisted = self.client.get("/api/data").get_json()["records"]["project"][0]
        self.assertEqual(persisted["status"], "Completed")
        self.assertEqual(persisted["startDate"], "2026-12-12")

    def test_mrp_uses_server_inventory_balance(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        self.post_json(
            "/api/inventory",
            {
                "material": "Cement",
                "category": "Cement",
                "unit": "Bags",
                "quantity": 100,
            },
        )
        response = self.post_json(
            "/api/records/mrp",
            {
                "material": "Cement",
                "requiredDate": "2026-12-20",
                "requiredQuantity": "75",
                "availableQuantity": "9999",
                "unit": "Bags",
            },
        )
        self.assertEqual(response.status_code, 201)
        record = response.get_json()["record"]
        self.assertEqual(record["availableQuantity"], "100")
        self.assertEqual(record["status"], "Available")
        self.assertEqual(record["shortageText"], "—")

    def test_each_connected_module_accepts_and_returns_records(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        self.post_json(
            "/api/inventory",
            {
                "material": "Cement",
                "category": "Cement",
                "unit": "Bags",
                "quantity": 100,
            },
        )
        payloads = {
            "project": {
                "name": "Site One",
                "client": "Client One",
                "type": "Residential",
                "location": "Test City",
                "budget": "0",
                "startDate": "2026-12-11",
                "status": "Not Started",
                "progress": "0%",
            },
            "wastage": {
                "material": "Cement",
                "project": "Site One",
                "quantity": "1",
                "unit": "Bags",
                "unitCost": "1",
                "reason": "Damaged",
                "status": "Investigating",
            },
            "stock": {
                "type": "Stock In",
                "material": "Cement",
                "quantity": "5",
                "unit": "Bags",
                "location": "Store",
                "date": "2026-12-11",
            },
            "bom": {
                "workItem": "Foundation",
                "project": "Site One",
                "components": "Cement: 5 bags",
                "cost": "10",
                "revision": "1",
                "status": "In Review",
            },
            "mrp": {
                "material": "Cement",
                "requiredDate": "2026-12-20",
                "requiredQuantity": "10",
                "availableQuantity": "0",
                "unit": "Bags",
            },
            "labor": {
                "name": "Worker One",
                "attendanceType": "Worker",
                "trade": "Mason",
                "project": "Site One",
                "date": "2026-12-11",
                "shift": "Day",
                "checkIn": "08:00",
                "checkOut": "17:00",
                "status": "Present",
            },
            "assets": {
                "name": "Mixer One",
                "category": "Plant & Machinery",
                "location": "Store",
                "purchaseValue": "500",
                "condition": "Good",
                "status": "Operational",
            },
            "maintenance": {
                "asset": "Mixer One",
                "type": "Inspection",
                "reportedBy": "Site Engineer",
                "scheduledDate": "2026-12-11",
                "cost": "20",
                "status": "Open",
            },
            "tasks": {
                "task": "Foundation inspection",
                "project": "Site One",
                "dueDate": "2026-12-20",
                "priority": "High",
                "status": "Scheduled",
            },
            "procurement": {
                "vendor": "Cement Supplier",
                "project": "Site One",
                "amount": "500",
                "orderDate": "2026-12-11",
                "status": "Pending",
            },
            "requisitions": {
                "items": [
                    {
                        "material": "Cement",
                        "requiredDate": "2026-12-20",
                        "shortageQuantity": "10",
                        "unit": "Bags",
                    }
                ],
                "status": "Pending",
            },
            "equipment": {
                "name": "Excavator",
                "site": "Site One",
                "condition": "Good",
                "status": "In Use",
            },
            "accounts": {
                "type": "Invoice",
                "party": "Client One",
                "date": "2026-12-11",
                "amount": "500",
                "status": "Pending",
            },
            "vendors": {
                "name": "Cement Supplier",
                "type": "Vendor",
                "outstanding": "0",
                "status": "Active",
            },
        }
        for module, payload in payloads.items():
            with self.subTest(module=module):
                response = self.post_json(f"/api/records/{module}", payload)
                self.assertEqual(response.status_code, 201, response.get_json())
                self.assertTrue(response.get_json()["record"]["recordId"])

        data = self.client.get("/api/data").get_json()
        for module in payloads:
            self.assertEqual(len(data["records"][module]), 1)

    def test_purchase_requisitions_reject_invalid_shortages(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        response = self.post_json(
            "/api/records/requisitions",
            {
                "items": [
                    {
                        "material": "Cement",
                        "requiredDate": "2026-12-20",
                        "shortageQuantity": "0",
                        "unit": "Bags",
                    }
                ],
                "status": "Pending",
            },
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Shortage quantity", response.get_json()["error"])
        valid_response = self.post_json(
            "/api/records/requisitions",
            {
                "items": [
                    {
                        "material": "Electrical cable",
                        "requiredDate": "2026-12-20",
                        "shortageQuantity": "2",
                        "unit": "Pieces",
                    }
                ],
                "status": "Pending",
            },
        )
        self.assertEqual(valid_response.status_code, 201, valid_response.get_json())

    def test_company_invitation_adds_user_to_same_company(self):
        self.assertEqual(self.register("owner@example.com", "Acme").status_code, 201)
        invite_response = self.post_json("/api/company/invite-code", {})
        self.assertEqual(invite_response.status_code, 200)
        code = invite_response.get_json()["inviteCode"]
        self.post_json("/api/auth/logout", {})
        self.csrf = self.client.get("/api/session").get_json()["csrfToken"]
        response = self.post_json(
            "/api/auth/register",
            {
                "name": "Team Member",
                "email": "member@example.com",
                "password": "another-secure-password",
                "inviteCode": code,
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["company"]["name"], "Acme")
        self.assertEqual(response.get_json()["user"]["role"], "member")
        denied = self.post_json("/api/company/invite-code", {})
        self.assertEqual(denied.status_code, 403)

    def test_mutations_require_csrf_token(self):
        response = self.client.post("/api/auth/register", json={})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
