import hashlib
import os
import re
import secrets
import uuid
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import Flask, g, jsonify, request, send_from_directory, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Numeric, UniqueConstraint
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash


db = SQLAlchemy()

MODULE_PREFIXES = {
    "project": "PRJ",
    "wastage": "MW",
    "stock": "ST",
    "bom": "BOM",
    "mrp": "MRP",
    "labor": "ATT",
    "assets": "AST",
    "maintenance": "MR",
    "tasks": "TASK",
    "procurement": "PO",
    "requisitions": "REQ",
    "equipment": "EQ",
    "accounts": "FIN",
    "vendors": "PTY",
    "measurement": "MB",
    "quality": "QC",
    "ra_bills": "RAB",
    "boq": "BOQ",
    "paver": "PVR",
}

REQUIRED_FIELDS = {
    "project": ("name", "client", "type", "location", "budget", "startDate", "status", "progress"),
    "wastage": ("material", "project", "quantity", "unit", "unitCost", "reason", "status"),
    "stock": ("type", "material", "quantity", "unit", "location", "date"),
    "bom": ("workItem", "project", "components", "cost", "revision", "status"),
    "mrp": ("material", "requiredDate", "requiredQuantity", "availableQuantity", "unit"),
    "labor": ("name", "attendanceType", "trade", "project", "date", "shift", "status"),
    "assets": ("name", "category", "location", "purchaseValue", "condition", "status"),
    "maintenance": ("asset", "type", "reportedBy", "scheduledDate", "cost", "status"),
    "tasks": ("task", "project", "dueDate", "priority", "status"),
    "procurement": ("vendor", "project", "amount", "orderDate", "status"),
    "requisitions": ("items", "status"),
    "equipment": ("name", "site", "condition", "status"),
    "accounts": ("type", "party", "date", "amount", "status"),
    "vendors": ("name", "type", "outstanding", "status"),
    "measurement": ("projectId", "boqItemId", "chainageFrom", "chainageTo", "quantity", "entryDate", "status"),
    "quality": (
        "projectId", "chainage", "layer", "testType", "sampleId",
        "testDate", "result", "status",
    ),
    "ra_bills": (
        "projectId", "billNumber", "periodFrom", "periodTo",
        "grossAmount", "deductions", "status",
    ),
    "boq": ("projectId", "itemCode", "workItem", "unit", "contractQuantity", "rate", "status"),
    "paver": (
        "projectId", "workDescription", "blockType", "designPattern",
        "quantity", "unit", "paverRate", "layingRate", "basePreparationRate",
        "wastagePercent", "paverThicknessMm", "paverGrade", "approvedSource",
        "baseLayer", "baseThicknessMm", "beddingMaterial", "beddingThicknessMm", "jointFiller",
        "specificationReference", "workStage",
    ),
}

SQFT_PER_SQM = Decimal("10.763910416709722")

ALLOWED_VALUES = {
    ("project", "status"): {"Not Started", "In Progress", "On Hold", "Completed"},
    ("stock", "type"): {"Stock In", "Stock Out"},
    ("wastage", "status"): {"Investigating", "Reviewed", "Approved"},
    ("bom", "status"): {"In Review", "Approved"},
    ("labor", "attendanceType"): {"Worker", "Staff", "Contractor"},
    ("labor", "trade"): {"Mason", "Carpenter", "Welder", "Electrician", "Operator", "Site Engineer", "Other"},
    ("labor", "shift"): {"Day", "Night"},
    ("labor", "status"): {"Present", "Absent", "Half Day", "Leave", "Overtime"},
    ("assets", "category"): {"Plant & Machinery", "Vehicles", "IT Equipment", "Other"},
    ("assets", "condition"): {"Excellent", "Good", "Fair", "Poor"},
    ("assets", "status"): {"Operational", "Maintenance", "Retired"},
    ("maintenance", "type"): {"Preventive", "Breakdown", "Inspection"},
    ("maintenance", "status"): {"Open", "In Progress", "Completed", "Overdue"},
    ("tasks", "priority"): {"High", "Medium", "Normal"},
    ("tasks", "status"): {"Scheduled", "In Progress", "Completed", "Blocked"},
    ("procurement", "status"): {"Pending", "Approved", "Received", "Cancelled"},
    ("requisitions", "status"): {"Pending", "Ordered", "Cancelled"},
    ("equipment", "condition"): {"Excellent", "Good", "Fair", "Poor"},
    ("equipment", "status"): {"In Use", "Idle", "Maintenance"},
    ("accounts", "type"): {"Invoice", "Bill", "Receipt"},
    ("accounts", "status"): {"Pending", "Cleared", "Overdue"},
    ("vendors", "type"): {"Vendor", "Client"},
    ("vendors", "status"): {"Active", "Review", "Inactive"},
    ("measurement", "status"): {"Draft", "Submitted", "Certified", "Rejected"},
    ("boq", "unit"): {"m", "m2", "m3", "tonne", "each"},
    ("boq", "status"): {"Active", "On Hold", "Completed"},
    ("quality", "testType"): {"Field Density", "Gradation", "Bitumen Content", "Concrete Cube"},
    ("quality", "status"): {"Pending", "Pass", "Fail", "Hold"},
    ("ra_bills", "status"): {"Draft", "Submitted", "Under Review", "Certified", "Paid"},
    ("paver", "blockType"): {
        "Interlocking I-shape", "Zigzag / Uni-paver", "Rectangular",
        "Square", "Permeable", "Tactile", "Other",
    },
    ("paver", "designPattern"): {
        "Herringbone 45°", "Herringbone 90°", "Stretcher / running bond",
        "Basket weave", "Custom / other",
    },
    ("paver", "unit"): {"sq.ft", "sq.m"},
    ("paver", "workStage"): {
        "Planned", "Subgrade preparation", "Base preparation",
        "Bedding course", "Block laying", "Joint filling & compaction",
        "Final inspection", "Completed",
    },
}


class Company(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(120), nullable=False)
    invite_code_hash = db.Column(db.String(64), nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)


class User(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey("company.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(254), nullable=False, unique=True, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="member")


class ERPRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.String(36), db.ForeignKey("company.id"), nullable=False, index=True)
    module = db.Column(db.String(32), nullable=False)
    record_id = db.Column(db.String(64), nullable=False)
    data = db.Column(db.JSON, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    __table_args__ = (UniqueConstraint("company_id", "module", "record_id"),)


class InventoryItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.String(36), db.ForeignKey("company.id"), nullable=False, index=True)
    material = db.Column(db.String(160), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    unit = db.Column(db.String(32), nullable=False)
    quantity = db.Column(Numeric(18, 6, asdecimal=True), nullable=False, default=Decimal("0"))
    available = db.Column(Numeric(18, 6, asdecimal=True), nullable=False, default=Decimal("0"))
    __table_args__ = (UniqueConstraint("company_id", "material"),)


def _json_error(message, status):
    return jsonify({"error": message}), status


def _csrf_token():
    token = session.get("_csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


def _invite_hash(code):
    return hashlib.sha256(code.encode("utf-8")).hexdigest()


def _effective_role(role):
    if role in {"owner", "admin"}:
        return "admin"
    if role in {"member", "manager"}:
        return "manager"
    if role == "labor":
        return "labor"
    return None


def _public_user(user):
    return {"name": user.name, "email": user.email, "role": _effective_role(user.role)}


def _require_user(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None
        if user is None:
            session.clear()
            return _json_error("Please sign in to continue.", 401)
        company = db.session.get(Company, user.company_id)
        if company is None:
            session.clear()
            return _json_error("The account's company could not be found.", 401)
        role = _effective_role(user.role)
        if role is None:
            session.clear()
            return _json_error("This account has an unsupported role. Contact your company administrator.", 403)
        g.user = user
        g.company = company
        g.role = role
        return view(*args, **kwargs)

    return wrapped


def _record_json(record):
    data = dict(record.data)
    data["createdAt"] = record.created_at.isoformat()
    return data


def _inventory_json(item):
    ratio = item.available / item.quantity if item.quantity > 0 else 0
    status = "Critical" if item.available <= 0 or ratio <= Decimal("0.1") else (
        "Low Stock" if ratio <= Decimal("0.25") else "Available"
    )
    return {
        "material": item.material,
        "category": item.category,
        "quantity": float(item.quantity),
        "unit": item.unit,
        "available": float(item.available),
        "status": status,
    }


def _finite_number(value, name, minimum=0):
    try:
        number = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError(f"{name} must be a number.")
    if not number.is_finite() or number < Decimal(str(minimum)):
        raise ValueError(f"{name} must be at least {minimum}.")
    return number


def _validate_record(module, data):
    for field in REQUIRED_FIELDS[module]:
        if data.get(field) is None or not str(data[field]).strip():
            raise ValueError(f"{field} is required.")

    for field, values in ALLOWED_VALUES.items():
        if field[0] == module and data.get(field[1]) not in values:
            raise ValueError(f"Choose a valid {field[1]}.")

    if module == "requisitions":
        items = data["items"]
        if not isinstance(items, list) or not items or len(items) > 100:
            raise ValueError("A requisition must contain between 1 and 100 shortage items.")
        valid_units = {"Bags", "kg", "Tonnes", "Cubic m", "Pieces", "Litres"}
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("Each requisition item must contain material details.")
            material = str(item.get("material", "")).strip()
            required_date = str(item.get("requiredDate", "")).strip()
            unit = str(item.get("unit", "")).strip()
            if not material or len(material) > 160:
                raise ValueError("Each requisition item must include a material name.")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", required_date):
                raise ValueError("Each requisition item must include a valid required date.")
            try:
                datetime.strptime(required_date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Each requisition item must include a valid required date.")
            if unit not in valid_units:
                raise ValueError("Choose a valid requisition unit.")
            _finite_number(item.get("shortageQuantity"), "Shortage quantity", 0.01)

    numeric_fields = {
        "project": (("budget", 0), ("progress", 0)),
        "wastage": (("quantity", 0.01), ("unitCost", 0)),
        "stock": (("quantity", 0.01),),
        "bom": (("cost", 0), ("revision", 1)),
        "mrp": (("requiredQuantity", 0.01),),
        "assets": (("purchaseValue", 0),),
        "maintenance": (("cost", 0),),
        "procurement": (("amount", 0),),
        "accounts": (("amount", 0),),
        "vendors": (("outstanding", 0),),
        "measurement": (
            ("chainageFrom", 0), ("chainageTo", 0), ("quantity", 0.01),
        ),
        "quality": (("chainage", 0),),
        "ra_bills": (("grossAmount", 0), ("deductions", 0)),
        "boq": (("contractQuantity", 0.01), ("rate", 0)),
        "paver": (
            ("quantity", 0.01), ("paverRate", 0.01), ("layingRate", 0),
            ("basePreparationRate", 0), ("wastagePercent", 0),
            ("paverThicknessMm", 1), ("baseThicknessMm", 1),
            ("beddingThicknessMm", 1),
        ),
    }
    for field, minimum in numeric_fields.get(module, ()):
        value = data[field]
        if module == "project" and field == "progress":
            value = str(value).removesuffix("%")
        number = _finite_number(value, field, minimum)
        if module == "project" and field == "progress" and number > Decimal("100"):
            raise ValueError("Progress must be between 0 and 100.")
        if module == "bom" and field == "revision" and number != number.to_integral_value():
            raise ValueError("Revision must be a whole number.")

    if module in {"measurement", "quality", "ra_bills"}:
        date_fields = {
            "measurement": ("entryDate",),
            "quality": ("testDate",),
            "ra_bills": ("periodFrom", "periodTo"),
        }[module]
        for field in date_fields:
            value = str(data.get(field, ""))
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                raise ValueError(f"{field} must be a valid date.")
            try:
                datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ValueError(f"{field} must be a valid date.")

    if module == "measurement":
        if _finite_number(data["chainageTo"], "Ending chainage") <= _finite_number(
            data["chainageFrom"], "Starting chainage"
        ):
            raise ValueError("Ending chainage must be greater than starting chainage.")
    elif module == "boq":
        if len(str(data["itemCode"]).strip()) > 80:
            raise ValueError("BOQ item code must be 80 characters or fewer.")
        if len(str(data["workItem"]).strip()) > 300:
            raise ValueError("BOQ work item must be 300 characters or fewer.")
    elif module == "paver":
        if _finite_number(data["wastagePercent"], "Wastage allowance") > Decimal("100"):
            raise ValueError("Wastage allowance must be between 0 and 100 percent.")
        if len(str(data["workDescription"]).strip()) > 240:
            raise ValueError("Work description must be 240 characters or fewer.")
        for field in (
            "paverGrade", "approvedSource", "baseLayer", "beddingMaterial",
            "jointFiller", "specificationReference",
        ):
            if len(str(data[field]).strip()) > 240:
                raise ValueError(f"{field} must be 240 characters or fewer.")
    elif module == "quality":
        if not str(data["sampleId"]).strip() or len(str(data["sampleId"])) > 80:
            raise ValueError("Sample ID must be between 1 and 80 characters.")
        if not str(data["layer"]).strip() or len(str(data["layer"])) > 120:
            raise ValueError("Enter a layer or material description up to 120 characters.")
        if len(str(data["result"])) > 160:
            raise ValueError("Test result must be 160 characters or fewer.")
        if len(str(data.get("remarks", ""))) > 1000:
            raise ValueError("Remarks must be 1000 characters or fewer.")
    elif module == "ra_bills":
        if data["periodTo"] < data["periodFrom"]:
            raise ValueError("Bill period end date must be on or after the start date.")
        if _finite_number(data["deductions"], "Deductions") > _finite_number(
            data["grossAmount"], "Gross amount"
        ):
            raise ValueError("Deductions cannot exceed the gross bill amount.")

    if module == "labor" and data.get("status") not in {"Absent", "Leave"}:
        for field in ("checkIn", "checkOut"):
            if not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", str(data.get(field, ""))):
                raise ValueError("Check-in and check-out times are required for an attended shift.")


def _update_inventory_for_record(module, data, company_id):
    if module not in ("stock", "wastage"):
        return None

    material = str(data.get("material", "")).strip()
    if not material:
        raise ValueError("Select a material.")
    item = (
        InventoryItem.query.filter_by(company_id=company_id, material=material)
        .with_for_update()
        .first()
    )
    if item is None:
        raise ValueError("That material is not in this company's inventory.")
    if data.get("unit") != item.unit:
        raise ValueError("Select the inventory unit for this material.")

    quantity = _finite_number(data.get("quantity"), "Quantity", 0.01)
    is_stock_in = module == "stock" and data.get("type") == "Stock In"
    if module == "stock" and data.get("type") not in ("Stock In", "Stock Out"):
        raise ValueError("Choose Stock In or Stock Out.")
    if not is_stock_in and quantity > item.available:
        raise ValueError("Quantity exceeds the available stock.")

    if is_stock_in:
        item.quantity += quantity
        item.available += quantity
    else:
        item.quantity -= quantity
        item.available -= quantity
    return item


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    is_production = os.environ.get("APP_ENV", "").lower() == "production"
    secret_key = os.environ.get("SECRET_KEY")
    if is_production and not secret_key:
        raise RuntimeError("SECRET_KEY must be configured when APP_ENV=production.")

    database_url = os.environ.get(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(app.instance_path, "construction_erp.db").replace("\\", "/"),
    )
    database_url = normalize_database_url(database_url)

    app.config.update(
        SECRET_KEY=secret_key or secrets.token_hex(32),
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        MAX_CONTENT_LENGTH=64 * 1024,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
        PERMANENT_SESSION_LIFETIME=60 * 60 * 12,
    )
    if test_config:
        app.config.update(test_config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.after_request
    def add_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("X-Frame-Options", "DENY")
        return response

    @app.before_request
    def require_csrf_for_writes():
        if request.path.startswith("/api/") and request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            expected = session.get("_csrf_token")
            provided = request.headers.get("X-CSRF-Token", "")
            if not expected or not secrets.compare_digest(expected, provided):
                return _json_error("Your session token expired. Refresh the page and try again.", 403)
        return None

    @app.get("/")
    def index():
        return send_from_directory(app.root_path, "project.html")

    @app.get("/api/session")
    def get_session():
        user_id = session.get("user_id")
        user = db.session.get(User, user_id) if user_id else None
        company = db.session.get(Company, user.company_id) if user else None
        if user is None or company is None or _effective_role(user.role) is None:
            if user is not None:
                session.clear()
            return jsonify({"authenticated": False, "csrfToken": _csrf_token()})
        return jsonify(
            {
                "authenticated": True,
                "csrfToken": _csrf_token(),
                "user": _public_user(user),
                "company": {"name": company.name},
            }
        )

    @app.post("/api/auth/register")
    def register():
        payload = request.get_json()
        if not isinstance(payload, dict):
            return _json_error("Provide registration details.", 400)
        name = str(payload.get("name", "")).strip()
        email = str(payload.get("email", "")).strip().lower()
        password = str(payload.get("password", ""))
        company_name = str(payload.get("companyName", "")).strip()
        invite_code = str(payload.get("inviteCode", "")).strip()
        if not name or len(name) > 120:
            return _json_error("Enter your name (up to 120 characters).", 400)
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 254:
            return _json_error("Enter a valid email address.", 400)
        if len(password) < 12:
            return _json_error("Use a password with at least 12 characters.", 400)
        if User.query.filter_by(email=email).first():
            return _json_error("An account already exists for that email. Sign in instead.", 409)

        if invite_code:
            company = Company.query.filter_by(invite_code_hash=_invite_hash(invite_code)).first()
            if company is None:
                return _json_error("That company invitation code is invalid or expired.", 400)
            prefix, separator, _ = invite_code.partition(".")
            role = prefix.lower() if separator else "manager"
            if role not in {"manager", "labor"}:
                return _json_error("That company invitation code has an invalid role.", 400)
        else:
            if not company_name or len(company_name) > 120:
                return _json_error("Enter your company name, or use a teammate's invitation code.", 400)
            company = Company(name=company_name)
            db.session.add(company)
            db.session.flush()
            role = "owner"

        user = User(
            company_id=company.id,
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role=role,
        )
        db.session.add(user)
        db.session.commit()
        session.clear()
        session.permanent = True
        session["user_id"] = user.id
        token = _csrf_token()
        return jsonify(
            {
                "authenticated": True,
                "csrfToken": token,
                "user": _public_user(user),
                "company": {"name": company.name},
            }
        ), 201

    @app.post("/api/auth/login")
    def login():
        payload = request.get_json()
        if not isinstance(payload, dict):
            return _json_error("Provide your email and password.", 400)
        email = str(payload.get("email", "")).strip().lower()
        password = str(payload.get("password", ""))
        requested_role = str(payload.get("role", "")).strip().lower()
        if requested_role not in {"admin", "manager", "labor"}:
            return _json_error("Choose Admin / Owner, Manager, or Labour before signing in.", 400)
        user = User.query.filter_by(email=email).first()
        if (
            user is None
            or not check_password_hash(user.password_hash, password)
            or _effective_role(user.role) != requested_role
        ):
            return _json_error("Sign-in details do not match the selected role.", 401)
        company = db.session.get(Company, user.company_id)
        if company is None:
            return _json_error("The account's company could not be found.", 401)
        session.clear()
        session.permanent = True
        session["user_id"] = user.id
        token = _csrf_token()
        return jsonify(
            {
                "authenticated": True,
                "csrfToken": token,
                "user": _public_user(user),
                "company": {"name": company.name},
            }
        )

    @app.post("/api/auth/logout")
    def logout():
        session.clear()
        return jsonify({"authenticated": False})

    @app.post("/api/company/invite-code")
    @_require_user
    def create_invite_code():
        if g.role != "admin":
            return _json_error("Only the company owner can create an invitation code.", 403)
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return _json_error("Choose Manager or Labour for the invitation.", 400)
        role = str(payload.get("role", "manager")).strip().lower()
        if role not in {"manager", "labor"}:
            return _json_error("Choose Manager or Labour for the invitation.", 400)
        code = f"{role}.{secrets.token_urlsafe(24)}"
        g.company.invite_code_hash = _invite_hash(code)
        db.session.commit()
        return jsonify({"inviteCode": code})

    @app.get("/api/data")
    @_require_user
    def get_company_data():
        records = ERPRecord.query.filter_by(company_id=g.company.id).order_by(ERPRecord.created_at).all()
        by_module = {module: [] for module in MODULE_PREFIXES}
        for record in records:
            if g.role == "labor":
                if record.module == "tasks":
                    if record.data.get("assignedUserId") != g.user.id:
                        continue
                elif record.module == "labor":
                    if record.data.get("userId") != g.user.id:
                        continue
                else:
                    continue
            by_module[record.module].append(_record_json(record))
        if g.role == "labor":
            inventory_data = []
            team = []
        else:
            inventory = InventoryItem.query.filter_by(
                company_id=g.company.id
            ).order_by(InventoryItem.material).all()
            inventory_data = [_inventory_json(item) for item in inventory]
            team = [
                {"id": user.id, "name": user.name, "role": _effective_role(user.role)}
                for user in User.query.filter_by(company_id=g.company.id).order_by(User.name).all()
                if _effective_role(user.role) in {"manager", "labor"}
            ]
        return jsonify({"records": by_module, "inventory": inventory_data, "team": team})

    @app.post("/api/inventory")
    @_require_user
    def create_inventory_item():
        if g.role == "labor":
            return _json_error("Labour accounts cannot change company inventory.", 403)
        payload = request.get_json()
        if not isinstance(payload, dict):
            return _json_error("Provide material details.", 400)
        material = str(payload.get("material", "")).strip()
        category = str(payload.get("category", "")).strip()
        unit = str(payload.get("unit", "")).strip()
        if not material or len(material) > 160 or not category or len(category) > 80 or not unit or len(unit) > 32:
            return _json_error("Enter a material name, category, and unit.", 400)
        try:
            quantity = _finite_number(payload.get("quantity"), "Starting quantity")
        except ValueError as error:
            return _json_error(str(error), 400)
        if InventoryItem.query.filter_by(company_id=g.company.id, material=material).first():
            return _json_error("That material is already in this company's inventory.", 409)
        item = InventoryItem(
            company_id=g.company.id,
            material=material,
            category=category,
            unit=unit,
            quantity=quantity,
            available=quantity,
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({"inventory": _inventory_json(item)}), 201

    @app.post("/api/records/<module>")
    @_require_user
    def create_record(module):
        if module not in MODULE_PREFIXES:
            return _json_error("Unknown ERP module.", 404)
        if g.role == "labor" and module != "labor":
            return _json_error("Labour accounts can only submit their own attendance.", 403)
        payload = request.get_json()
        if not isinstance(payload, dict) or not payload:
            return _json_error("Provide record details.", 400)
        if len(str(payload)) > 48 * 1024:
            return _json_error("Record is too large.", 413)

        data = dict(payload)
        if module == "labor" and g.role == "labor":
            data["name"] = g.user.name
            data["attendanceType"] = "Worker"
            data["userId"] = g.user.id
        elif module == "labor":
            data.pop("userId", None)
        if module == "tasks":
            assigned_user_id = str(data.get("assignedUserId", "")).strip()
            if assigned_user_id:
                assigned_user = User.query.filter_by(
                    company_id=g.company.id, id=assigned_user_id
                ).first()
                if assigned_user is None or _effective_role(assigned_user.role) != "labor":
                    return _json_error("Assign the task to a Labour account in your company.", 400)
                data["assignedUserId"] = assigned_user.id
                data["assignedTo"] = assigned_user.name
            else:
                data.pop("assignedUserId", None)
                data["assignedTo"] = str(data.get("assignedTo", "")).strip() or "—"
        record_id = f"{MODULE_PREFIXES[module]}-{uuid.uuid4().hex[:12].upper()}"
        data["recordId"] = record_id
        try:
            _validate_record(module, data)
            if module == "labor" and g.role == "labor":
                assigned_projects = {
                    task.data.get("project")
                    for task in ERPRecord.query.filter_by(
                        company_id=g.company.id, module="tasks"
                    ).all()
                    if task.data.get("assignedUserId") == g.user.id
                }
                if data["project"] not in assigned_projects:
                    raise ValueError("You can record attendance only for a project assigned to you.")

            if module in {"measurement", "quality", "ra_bills", "boq", "paver"}:
                project = ERPRecord.query.filter_by(
                    company_id=g.company.id,
                    module="project",
                    record_id=str(data["projectId"]).strip(),
                ).first()
                if project is None:
                    raise ValueError("Select a project in your company.")
                data["projectId"] = project.record_id
                data["project"] = str(project.data.get("name", ""))

            if module == "boq":
                existing_items = ERPRecord.query.filter_by(
                    company_id=g.company.id, module="boq"
                ).all()
                item_code = str(data["itemCode"]).strip().casefold()
                if any(
                    entry.data.get("projectId") == data["projectId"]
                    and str(entry.data.get("itemCode", "")).strip().casefold() == item_code
                    for entry in existing_items
                ):
                    raise ValueError("That BOQ item code already exists for this project.")
                contract_quantity = _finite_number(data["contractQuantity"], "Contract quantity", 0.01)
                rate = _finite_number(data["rate"], "Rate")
                contract_value = contract_quantity * rate
                data["itemCode"] = str(data["itemCode"]).strip()
                data["workItem"] = str(data["workItem"]).strip()
                data["contractQuantityText"] = f"{contract_quantity:g} {data['unit']}"
                data["rateText"] = f"₹{rate:,.2f}"
                data["contractValue"] = format(contract_value, "f")
                data["contractValueText"] = f"₹{contract_value:,.2f}"

            if module == "measurement":
                boq_item = ERPRecord.query.filter_by(
                    company_id=g.company.id,
                    module="boq",
                    record_id=str(data["boqItemId"]).strip(),
                ).with_for_update().first()
                if boq_item is None:
                    raise ValueError("Select a BOQ item in your company.")
                if boq_item.data.get("projectId") != data["projectId"]:
                    raise ValueError("The BOQ item must belong to the selected project.")
                if boq_item.data.get("status") != "Active":
                    raise ValueError("Only active BOQ items can be measured.")

                quantity = _finite_number(data["quantity"], "Quantity", 0.01)
                contract_quantity = _finite_number(
                    boq_item.data.get("contractQuantity"), "Contract quantity", 0.01
                )
                previous_measurements = ERPRecord.query.filter_by(
                    company_id=g.company.id, module="measurement"
                ).all()
                measured_quantity = sum(
                    (
                        _finite_number(entry.data.get("quantity"), "Measured quantity")
                        for entry in previous_measurements
                        if entry.data.get("boqItemId") == boq_item.record_id
                        and entry.data.get("status") != "Rejected"
                    ),
                    Decimal("0"),
                )
                if measured_quantity + quantity > contract_quantity:
                    remaining = max(Decimal("0"), contract_quantity - measured_quantity)
                    raise ValueError(
                        f"Measured quantity exceeds the BOQ balance of {remaining:g} {boq_item.data['unit']}."
                    )

                rate = _finite_number(boq_item.data.get("rate"), "BOQ rate")
                data["boqItemId"] = boq_item.record_id
                data["itemCode"] = boq_item.data["itemCode"]
                data["workItem"] = boq_item.data["workItem"]
                data["unit"] = boq_item.data["unit"]
                data["rate"] = format(rate, "f")
                amount = quantity * rate
                data["chainageText"] = (
                    f"Km {Decimal(str(data['chainageFrom'])):g} - "
                    f"Km {Decimal(str(data['chainageTo'])):g}"
                )
                data["quantityText"] = f"{quantity:g} {data['unit']}"
                data["amount"] = format(amount, "f")
                data["amountText"] = f"₹{amount:,.2f}"
            elif module == "quality":
                data["chainageText"] = f"Km {Decimal(str(data['chainage'])):g}"
            elif module == "ra_bills":
                bill_number = str(data["billNumber"]).strip()
                if len(bill_number) > 80:
                    raise ValueError("RA bill reference must be 80 characters or fewer.")
                existing_bills = ERPRecord.query.filter_by(
                    company_id=g.company.id, module="ra_bills"
                ).all()
                if any(
                    entry.data.get("projectId") == data["projectId"]
                    and str(entry.data.get("billNumber", "")).strip().casefold() == bill_number.casefold()
                    for entry in existing_bills
                ):
                    raise ValueError("That RA bill reference already exists for this project.")
                data["billNumber"] = bill_number
                gross = _finite_number(data["grossAmount"], "Gross amount")
                deductions = _finite_number(data["deductions"], "Deductions")
                net = gross - deductions
                data["periodText"] = f"{data['periodFrom']} — {data['periodTo']}"
                data["grossText"] = f"₹{gross:,.2f}"
                data["deductionsText"] = f"₹{deductions:,.2f}"
                data["netAmount"] = format(net, "f")
                data["netText"] = f"₹{net:,.2f}"
            elif module == "paver":
                for field in (
                    "workDescription", "paverGrade", "approvedSource", "baseLayer",
                    "beddingMaterial", "jointFiller", "specificationReference",
                ):
                    data[field] = str(data[field]).strip()
                data["blockSummary"] = f"{data['blockType']} / {data['designPattern']}"
                quantity = _finite_number(data["quantity"], "Area quantity", 0.01)
                if data["unit"] == "sq.ft":
                    area_sqft = quantity
                    area_sqm = quantity / SQFT_PER_SQM
                else:
                    area_sqm = quantity
                    area_sqft = quantity * SQFT_PER_SQM
                wastage_percent = _finite_number(data["wastagePercent"], "Wastage allowance")
                material_area_sqft = area_sqft * (
                    Decimal("1") + wastage_percent / Decimal("100")
                )
                paver_rate = _finite_number(data["paverRate"], "Paver rate", 0.01)
                laying_rate = _finite_number(data["layingRate"], "Laying rate")
                base_rate = _finite_number(data["basePreparationRate"], "Base preparation rate")
                paver_amount = material_area_sqft * paver_rate
                laying_amount = area_sqft * laying_rate
                base_amount = area_sqft * base_rate
                total_estimate = paver_amount + laying_amount + base_amount

                data["quantity"] = format(quantity, "f")
                data["paverRate"] = format(paver_rate, "f")
                data["layingRate"] = format(laying_rate, "f")
                data["basePreparationRate"] = format(base_rate, "f")
                data["wastagePercent"] = format(wastage_percent, "f")
                data["areaSqFt"] = format(area_sqft, "f")
                data["areaSqM"] = format(area_sqm, "f")
                data["materialAreaSqFt"] = format(material_area_sqft, "f")
                data["areaSqFtText"] = f"{area_sqft:,.2f} sq.ft"
                data["areaSqMText"] = f"{area_sqm:,.2f} sq.m"
                data["materialAreaSqFtText"] = f"{material_area_sqft:,.2f} sq.ft"
                data["paverAmount"] = format(paver_amount, "f")
                data["layingAmount"] = format(laying_amount, "f")
                data["basePreparationAmount"] = format(base_amount, "f")
                data["estimateTotal"] = format(total_estimate, "f")
                data["paverAmountText"] = f"₹{paver_amount:,.2f}"
                data["layingAmountText"] = f"₹{laying_amount:,.2f}"
                data["basePreparationAmountText"] = f"₹{base_amount:,.2f}"
                data["estimateTotalText"] = f"₹{total_estimate:,.2f}"
                data["paverRateText"] = f"₹{paver_rate:,.2f}/sq.ft"
                data["specificationSummary"] = (
                    f"{data['paverThicknessMm']} mm · {data['paverGrade']} · "
                    f"{data['baseLayer']} {data['baseThicknessMm']} mm base · "
                    f"{data['beddingMaterial']} {data['beddingThicknessMm']} mm bedding · "
                    f"Joints: {data['jointFiller']} · Ref: {data['specificationReference']}"
                )

            if module == "requisitions":
                item_count = len(data["items"])
                data["itemsCountText"] = f"{item_count} item" if item_count == 1 else f"{item_count} items"
                data["materialsText"] = ", ".join(
                    dict.fromkeys(str(item["material"]).strip() for item in data["items"])
                )
            item = _update_inventory_for_record(module, data, g.company.id)
            if module == "mrp":
                material = str(data.get("material", "")).strip()
                inventory_item = InventoryItem.query.filter_by(
                    company_id=g.company.id, material=material
                ).first()
                if inventory_item is None:
                    raise ValueError("That material is not in this company's inventory.")
                if data.get("unit") != inventory_item.unit:
                    raise ValueError("Select the inventory unit for this material.")
                required = _finite_number(data.get("requiredQuantity"), "Required quantity", 0.01)
                available = inventory_item.available
                shortage = max(0, required - available)
                data["availableQuantity"] = format(available.normalize(), "f")
                data["availableText"] = f"{available:g} {inventory_item.unit}"
                data["requiredText"] = f"{required:g} {inventory_item.unit}"
                data["shortageText"] = f"{shortage:g} {inventory_item.unit}" if shortage else "—"
                data["action"] = "Purchase Requisition" if shortage else "Reserve stock"
                data["status"] = "Action Needed" if shortage else "Available"

            record = ERPRecord(
                company_id=g.company.id,
                module=module,
                record_id=record_id,
                data=data,
            )
            db.session.add(record)
            db.session.commit()
        except ValueError as error:
            db.session.rollback()
            return _json_error(str(error), 400)
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Could not save an ERP record.")
            return _json_error("The record could not be saved. Please try again.", 500)

        response = {"record": _record_json(record)}
        if item is not None:
            response["inventory"] = _inventory_json(item)
        return jsonify(response), 201

    @app.put("/api/records/projects/<record_id>")
    @_require_user
    def update_project(record_id):
        if g.role == "labor":
            return _json_error("Labour accounts cannot change project records.", 403)
        payload = request.get_json()
        if not isinstance(payload, dict):
            return _json_error("Provide project status details.", 400)
        status = payload.get("status")
        if status not in {"Not Started", "In Progress", "On Hold", "Completed"}:
            return _json_error("Choose a valid project status.", 400)
        try:
            progress = _finite_number(payload.get("progress"), "Progress")
        except ValueError as error:
            return _json_error(str(error), 400)
        if progress > 100:
            return _json_error("Progress must be between 0 and 100.", 400)
        if status == "Completed":
            progress = 100
        elif status == "Not Started":
            progress = 0

        record = ERPRecord.query.filter_by(
            company_id=g.company.id, module="project", record_id=record_id
        ).first()
        if record is None:
            return _json_error("Project not found.", 404)
        data = dict(record.data)
        data.update(
            {
                "status": status,
                "progress": f"{progress:g}%",
                "startDate": str(payload.get("startDate", ""))[:10],
            }
        )
        record.data = data
        db.session.commit()
        return jsonify({"record": _record_json(record)})

    @app.errorhandler(413)
    def too_large(_error):
        return _json_error("Request is too large.", 413)

    return app


def normalize_database_url(database_url):
    for scheme in ("postgres://", "postgresql://"):
        if database_url.startswith(scheme):
            return "postgresql+psycopg://" + database_url[len(scheme):]
    return database_url


app = create_app()


if __name__ == "__main__":
    from waitress import serve

    if os.environ.get("APP_ENV", "").lower() == "production":
        serve(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
    else:
        app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)
