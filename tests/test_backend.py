import unittest
from decimal import Decimal

from app import User, create_app, db, normalize_database_url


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

    def test_highway_records_link_to_projects_and_calculate_amounts(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        project_response = self.post_json(
            "/api/records/project",
            {
                "name": "Highway Demo Package",
                "client": "Sample Authority",
                "type": "Roads & Highways",
                "location": "Sample District",
                "budget": "250000000",
                "startDate": "2026-12-11",
                "status": "In Progress",
                "progress": "35",
            },
        )
        self.assertEqual(project_response.status_code, 201)
        project_id = project_response.get_json()["record"]["recordId"]

        boq = self.post_json(
            "/api/records/boq",
            {
                "projectId": project_id,
                "itemCode": "BOQ-01",
                "workItem": "Granular sub-base",
                "unit": "m3",
                "contractQuantity": "1000",
                "rate": "1250",
                "status": "Active",
            },
        )
        self.assertEqual(boq.status_code, 201, boq.get_json())
        boq_id = boq.get_json()["record"]["recordId"]

        measurement = self.post_json(
            "/api/records/measurement",
            {
                "projectId": project_id,
                "boqItemId": boq_id,
                "chainageFrom": "12.000",
                "chainageTo": "12.250",
                "quantity": "250",
                "entryDate": "2026-12-11",
                "status": "Submitted",
            },
        )
        self.assertEqual(measurement.status_code, 201, measurement.get_json())
        measurement_record = measurement.get_json()["record"]
        self.assertEqual(measurement_record["project"], "Highway Demo Package")
        self.assertEqual(measurement_record["itemCode"], "BOQ-01")
        self.assertEqual(measurement_record["unit"], "m3")
        self.assertEqual(measurement_record["amount"], "312500")
        self.assertEqual(measurement_record["chainageText"], "Km 12.000 - Km 12.250")

        over_measured = self.post_json(
            "/api/records/measurement",
            {
                "projectId": project_id,
                "boqItemId": boq_id,
                "chainageFrom": "12.250",
                "chainageTo": "12.500",
                "quantity": "800",
                "entryDate": "2026-12-11",
                "status": "Draft",
            },
        )
        self.assertEqual(over_measured.status_code, 400)
        self.assertIn("BOQ balance", over_measured.get_json()["error"])

        quality = self.post_json(
            "/api/records/quality",
            {
                "projectId": project_id,
                "chainage": "12.125",
                "layer": "Granular sub-base",
                "testType": "Field Density",
                "sampleId": "FDT-0125",
                "testDate": "2026-12-11",
                "result": "2.18 g/cc",
                "status": "Pass",
                "remarks": "Sample result for demonstration.",
            },
        )
        self.assertEqual(quality.status_code, 201, quality.get_json())
        self.assertEqual(quality.get_json()["record"]["chainageText"], "Km 12.125")

        bill = self.post_json(
            "/api/records/ra_bills",
            {
                "projectId": project_id,
                "billNumber": "RA-01",
                "periodFrom": "2026-11-01",
                "periodTo": "2026-11-30",
                "grossAmount": "1500000",
                "deductions": "150000",
                "status": "Submitted",
            },
        )
        self.assertEqual(bill.status_code, 201, bill.get_json())
        self.assertEqual(bill.get_json()["record"]["netAmount"], "1350000")
        self.assertEqual(bill.get_json()["record"]["netText"], "₹1,350,000.00")

        duplicate_bill = self.post_json(
            "/api/records/ra_bills",
            {
                "projectId": project_id,
                "billNumber": "RA-01",
                "periodFrom": "2026-12-01",
                "periodTo": "2026-12-31",
                "grossAmount": "2000000",
                "deductions": "100000",
                "status": "Draft",
            },
        )
        self.assertEqual(duplicate_bill.status_code, 400)
        self.assertIn("already exists", duplicate_bill.get_json()["error"])

        invalid_reference = self.post_json(
            "/api/records/quality",
            {
                "projectId": "PRJ-NOT-IN-COMPANY",
                "chainage": "12.125",
                "layer": "Granular sub-base",
                "testType": "Field Density",
                "sampleId": "FDT-0126",
                "testDate": "2026-12-11",
                "result": "2.18 g/cc",
                "status": "Pass",
            },
        )
        self.assertEqual(invalid_reference.status_code, 400)
        excessive_deduction = self.post_json(
            "/api/records/ra_bills",
            {
                "projectId": project_id,
                "billNumber": "RA-02",
                "periodFrom": "2026-11-01",
                "periodTo": "2026-11-30",
                "grossAmount": "1000",
                "deductions": "1001",
                "status": "Draft",
            },
        )
        self.assertEqual(excessive_deduction.status_code, 400)

    def test_paver_estimate_converts_area_and_calculates_boq_lines(self):
        self.assertEqual(self.register("owner@example.com").status_code, 201)
        project = self.post_json(
            "/api/records/project",
            {
                "name": "Paver Access Road",
                "client": "Test Client",
                "type": "Roads & Highways",
                "location": "Test District",
                "budget": "1000000",
                "startDate": "2026-12-11",
                "status": "In Progress",
                "progress": "10%",
            },
        )
        self.assertEqual(project.status_code, 201)
        payload = {
            "projectId": project.get_json()["record"]["recordId"],
            "workDescription": "Access road section A",
            "blockType": "Interlocking I-shape",
            "designPattern": "Herringbone 90°",
            "quantity": "10",
            "unit": "sq.m",
            "paverRate": "100",
            "basePreparationRate": "30",
            "layingRate": "20",
            "wastagePercent": "5",
            "paverThicknessMm": "80",
            "paverGrade": "As approved for this project",
            "approvedSource": "Approved Supplier",
            "baseLayer": "Specified granular base",
            "baseThicknessMm": "200",
            "beddingMaterial": "Specified bedding sand",
            "beddingThicknessMm": "30",
            "jointFiller": "Specified jointing sand",
            "specificationReference": "Drawing RD-01, clause 4.2",
            "workStage": "Planned",
        }
        response = self.post_json("/api/records/paver", payload)
        self.assertEqual(response.status_code, 201, response.get_json())
        record = response.get_json()["record"]
        expected_area_sqft = Decimal("10") * Decimal("10.763910416709722")
        expected_material_sqft = expected_area_sqft * Decimal("1.05")
        expected_paver_amount = expected_material_sqft * Decimal("100")
        expected_base_amount = expected_area_sqft * Decimal("30")
        expected_laying_amount = expected_area_sqft * Decimal("20")
        self.assertEqual(Decimal(record["areaSqFt"]), expected_area_sqft)
        self.assertEqual(Decimal(record["areaSqM"]), Decimal("10"))
        self.assertEqual(Decimal(record["materialAreaSqFt"]), expected_material_sqft)
        self.assertEqual(Decimal(record["paverAmount"]), expected_paver_amount)
        self.assertEqual(Decimal(record["basePreparationAmount"]), expected_base_amount)
        self.assertEqual(Decimal(record["layingAmount"]), expected_laying_amount)
        self.assertEqual(
            Decimal(record["estimateTotal"]),
            expected_paver_amount + expected_base_amount + expected_laying_amount,
        )
        self.assertEqual(record["blockSummary"], "Interlocking I-shape / Herringbone 90°")
        self.assertIn("Drawing RD-01", record["specificationSummary"])

        sqft_payload = dict(payload)
        sqft_payload.update(
            {
                "workDescription": "Service bay",
                "quantity": "100",
                "unit": "sq.ft",
                "paverRate": "50",
                "basePreparationRate": "0",
                "layingRate": "0",
                "wastagePercent": "0",
            }
        )
        sqft_response = self.post_json("/api/records/paver", sqft_payload)
        self.assertEqual(sqft_response.status_code, 201, sqft_response.get_json())
        sqft_record = sqft_response.get_json()["record"]
        self.assertEqual(Decimal(sqft_record["areaSqFt"]), Decimal("100"))
        self.assertEqual(
            Decimal(sqft_record["areaSqM"]),
            Decimal("100") / Decimal("10.763910416709722"),
        )
        persisted = self.client.get("/api/data").get_json()["records"]["paver"]
        self.assertEqual(len(persisted), 2)

        invalid_project = dict(payload)
        invalid_project["projectId"] = "PRJ-NOT-IN-COMPANY"
        rejected_project = self.post_json("/api/records/paver", invalid_project)
        self.assertEqual(rejected_project.status_code, 400)
        negative_rate = dict(payload)
        negative_rate["paverRate"] = "-1"
        rejected_rate = self.post_json("/api/records/paver", negative_rate)
        self.assertEqual(rejected_rate.status_code, 400)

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
        self.assertEqual(response.get_json()["user"]["role"], "manager")
        wrong_role = self.post_json(
            "/api/auth/login",
            {
                "email": "member@example.com",
                "password": "another-secure-password",
                "role": "labor",
            },
        )
        self.assertEqual(wrong_role.status_code, 401)
        manager_login = self.post_json(
            "/api/auth/login",
            {
                "email": "member@example.com",
                "password": "another-secure-password",
                "role": "manager",
            },
        )
        self.assertEqual(manager_login.status_code, 200)
        self.assertEqual(manager_login.get_json()["user"]["role"], "manager")
        denied = self.post_json("/api/company/invite-code", {})
        self.assertEqual(denied.status_code, 403)

    def test_labor_invitation_assignment_and_data_restrictions(self):
        self.assertEqual(self.register("owner@example.com", "Acme").status_code, 201)
        project = self.post_json(
            "/api/records/project",
            {
                "name": "Site One",
                "client": "Client One",
                "type": "Roads & Highways",
                "location": "Test City",
                "budget": "1000",
                "startDate": "2026-12-11",
                "status": "In Progress",
                "progress": "10%",
            },
        )
        self.assertEqual(project.status_code, 201)
        invite = self.post_json(
            "/api/company/invite-code", {"role": "labor"}
        )
        self.assertEqual(invite.status_code, 200)
        invite_code = invite.get_json()["inviteCode"]
        self.assertTrue(invite_code.startswith("labor."))
        self.post_json("/api/auth/logout", {})
        self.csrf = self.client.get("/api/session").get_json()["csrfToken"]
        labor_register = self.post_json(
            "/api/auth/register",
            {
                "name": "Worker One",
                "email": "worker@example.com",
                "password": "another-secure-password",
                "inviteCode": invite_code,
            },
        )
        self.assertEqual(labor_register.status_code, 201)
        self.assertEqual(labor_register.get_json()["user"]["role"], "labor")
        worker = User.query.filter_by(email="worker@example.com").one()

        self.post_json("/api/auth/logout", {})
        self.csrf = self.client.get("/api/session").get_json()["csrfToken"]
        owner_login = self.post_json(
            "/api/auth/login",
            {
                "email": "owner@example.com",
                "password": "a-secure-test-password",
                "role": "admin",
            },
        )
        self.assertEqual(owner_login.status_code, 200)
        assigned_task = self.post_json(
            "/api/records/tasks",
            {
                "task": "Check the work zone",
                "project": "Site One",
                "assignedUserId": worker.id,
                "dueDate": "2026-12-20",
                "priority": "High",
                "status": "Scheduled",
            },
        )
        self.assertEqual(assigned_task.status_code, 201)
        self.assertEqual(assigned_task.get_json()["record"]["assignedTo"], "Worker One")
        self.assertEqual(
            self.post_json(
                "/api/records/tasks",
                {
                    "task": "Unassigned daily log",
                    "project": "Site One",
                    "dueDate": "2026-12-20",
                    "priority": "Normal",
                    "status": "Scheduled",
                },
            ).status_code,
            201,
        )

        self.post_json("/api/auth/logout", {})
        self.csrf = self.client.get("/api/session").get_json()["csrfToken"]
        labor_login = self.post_json(
            "/api/auth/login",
            {
                "email": "worker@example.com",
                "password": "another-secure-password",
                "role": "labor",
            },
        )
        self.assertEqual(labor_login.status_code, 200)
        data = self.client.get("/api/data").get_json()
        self.assertEqual([task["task"] for task in data["records"]["tasks"]], ["Check the work zone"])
        self.assertEqual(data["records"]["project"], [])
        self.assertEqual(data["records"]["labor"], [])
        self.assertEqual(data["inventory"], [])
        self.assertEqual(data["team"], [])

        attendance = self.post_json(
            "/api/records/labor",
            {
                "name": "Someone Else",
                "attendanceType": "Staff",
                "trade": "Mason",
                "project": "Site One",
                "date": "2026-12-11",
                "shift": "Day",
                "checkIn": "08:00",
                "checkOut": "17:00",
                "status": "Present",
            },
        )
        self.assertEqual(attendance.status_code, 201)
        self.assertEqual(attendance.get_json()["record"]["name"], "Worker One")
        self.assertEqual(attendance.get_json()["record"]["attendanceType"], "Worker")
        self.assertEqual(attendance.get_json()["record"]["userId"], worker.id)
        self.assertEqual(len(self.client.get("/api/data").get_json()["records"]["labor"]), 1)

        denied_project = self.post_json(
            "/api/records/project",
            {
                "name": "Forbidden",
                "client": "Client",
                "type": "Residential",
                "location": "Test City",
                "budget": "0",
                "startDate": "2026-12-11",
                "status": "Not Started",
                "progress": "0%",
            },
        )
        self.assertEqual(denied_project.status_code, 403)
        denied_inventory = self.post_json(
            "/api/inventory",
            {"material": "Steel", "category": "Steel", "unit": "kg", "quantity": "10"},
        )
        self.assertEqual(denied_inventory.status_code, 403)
        unassigned_project_attendance = self.post_json(
            "/api/records/labor",
            {
                "trade": "Mason",
                "project": "Another Site",
                "date": "2026-12-11",
                "shift": "Day",
                "checkIn": "08:00",
                "checkOut": "17:00",
                "status": "Present",
            },
        )
        self.assertEqual(unassigned_project_attendance.status_code, 400)

    def test_mutations_require_csrf_token(self):
        response = self.client.post("/api/auth/register", json={})
        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
