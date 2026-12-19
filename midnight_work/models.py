from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from midnight_work import db, login_manager


def utcnow():
    return datetime.now(timezone.utc)


class AdminUser(UserMixin, db.Model):
    __tablename__ = "admin_users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_admin(user_id):
    return db.session.get(AdminUser, int(user_id))


class ServiceCategory(db.Model):
    __tablename__ = "service_categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    slug = db.Column(db.String(140), unique=True, nullable=False)
    description = db.Column(db.Text)
    sort_order = db.Column(db.Integer, default=0, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    services = db.relationship("Service", backref="category", cascade="all, delete-orphan")


class Service(db.Model):
    __tablename__ = "services"
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("service_categories.id"), nullable=False)
    name = db.Column(db.String(180), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    description = db.Column(db.Text)
    deliverables = db.Column(db.Text)
    pricing_type = db.Column(db.String(30), default="custom_quote", nullable=False)
    starting_price = db.Column(db.Numeric(12, 2))
    currency = db.Column(db.String(3), default="INR", nullable=False)
    turnaround_days = db.Column(db.Integer)
    is_active = db.Column(db.Boolean, default=True, nullable=False)


class PortfolioItem(db.Model):
    __tablename__ = "portfolio_items"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    summary = db.Column(db.Text)
    project_url = db.Column(db.String(500))
    image_path = db.Column(db.String(500))
    status = db.Column(db.String(30), default="completed", nullable=False)
    is_public = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)


class Credential(db.Model):
    __tablename__ = "credentials"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    issuer = db.Column(db.String(180))
    issued_on = db.Column(db.Date)
    credential_url = db.Column(db.String(500))
    file_path = db.Column(db.String(500))
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    is_public = db.Column(db.Boolean, default=False, nullable=False)


class Skill(db.Model):
    __tablename__ = "skills"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    group_name = db.Column(db.String(100))
    proficiency_note = db.Column(db.String(180))
    evidence_url = db.Column(db.String(500))
    is_public = db.Column(db.Boolean, default=True, nullable=False)


class Client(db.Model):
    """Private owner-side contact record; clients do not get accounts."""
    __tablename__ = "clients"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    email = db.Column(db.String(255))
    country = db.Column(db.String(100))
    preferred_contact = db.Column(db.String(40))
    contact_value = db.Column(db.String(255))
    private_notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)


class Inquiry(db.Model):
    __tablename__ = "inquiries"
    id = db.Column(db.Integer, primary_key=True)
    reference_code = db.Column(db.String(32), unique=True, nullable=False, index=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"))
    service_id = db.Column(db.Integer, db.ForeignKey("services.id"))
    project_description = db.Column(db.Text, nullable=False)
    budget_amount = db.Column(db.Numeric(12, 2))
    budget_currency = db.Column(db.String(3), default="INR")
    status = db.Column(db.String(30), default="new", nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    client = db.relationship("Client", backref="inquiries")
    service = db.relationship("Service")


class InquiryAttachment(db.Model):
    __tablename__ = "inquiry_attachments"
    id = db.Column(db.Integer, primary_key=True)
    inquiry_id = db.Column(db.Integer, db.ForeignKey("inquiries.id"), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    stored_path = db.Column(db.String(500), nullable=False)
    mime_type = db.Column(db.String(120))
    size_bytes = db.Column(db.Integer)
    inquiry = db.relationship("Inquiry", backref="attachments")


class Case(db.Model):
    __tablename__ = "cases"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    reference_code = db.Column(db.String(32), unique=True)
    description = db.Column(db.Text)
    status = db.Column(db.String(30), default="open", nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"))
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(30), default="planned", nullable=False)
    start_date = db.Column(db.Date)
    due_date = db.Column(db.Date)
    completed_at = db.Column(db.DateTime(timezone=True))
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"))


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"))
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"))
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(3), default="INR", nullable=False)
    method = db.Column(db.String(60))
    status = db.Column(db.String(30), default="pending", nullable=False)
    external_reference = db.Column(db.String(180))
    paid_at = db.Column(db.DateTime(timezone=True))


class Expense(db.Model):
    __tablename__ = "expenses"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    currency = db.Column(db.String(3), default="INR", nullable=False)
    category = db.Column(db.String(100))
    spent_on = db.Column(db.Date)
    notes = db.Column(db.Text)


class Task(db.Model):
    __tablename__ = "tasks"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(30), default="todo", nullable=False)
    due_at = db.Column(db.DateTime(timezone=True))
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"))


class AIConversation(db.Model):
    __tablename__ = "ai_conversations"
    id = db.Column(db.Integer, primary_key=True)
    visitor_language = db.Column(db.String(12), default="en")
    source = db.Column(db.String(30), default="midnight_guide")
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
    messages = db.relationship("AIMessage", backref="conversation", cascade="all, delete-orphan")


class AIMessage(db.Model):
    __tablename__ = "ai_messages"
    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey("ai_conversations.id"), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)


class Translation(db.Model):
    __tablename__ = "translations"
    id = db.Column(db.Integer, primary_key=True)
    language_code = db.Column(db.String(12), nullable=False, index=True)
    namespace = db.Column(db.String(80), default="public", nullable=False)
    translation_key = db.Column(db.String(180), nullable=False)
    translated_text = db.Column(db.Text, nullable=False)
    __table_args__ = (db.UniqueConstraint("language_code", "namespace", "translation_key"),)


class ContactChannel(db.Model):
    __tablename__ = "contact_channels"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    destination = db.Column(db.String(500), nullable=False)
    is_enabled = db.Column(db.Boolean, default=True, nullable=False)
    sort_order = db.Column(db.Integer, default=0, nullable=False)


class PaymentMethod(db.Model):
    __tablename__ = "payment_methods"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    instructions = db.Column(db.Text)
    payment_url = db.Column(db.String(500))
    is_enabled = db.Column(db.Boolean, default=False, nullable=False)


class ActivityLog(db.Model):
    __tablename__ = "activity_logs"
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(160), nullable=False)
    entity_type = db.Column(db.String(80))
    entity_id = db.Column(db.Integer)
    details = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=utcnow, nullable=False)
