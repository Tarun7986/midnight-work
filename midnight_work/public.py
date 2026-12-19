
import secrets

from flask import Blueprint, request, jsonify
from sqlalchemy import select

from midnight_work import db
from midnight_work.models import (
    ServiceCategory,
    Service,
    Client,
    Inquiry,
    PortfolioItem
)

public_bp = Blueprint("public", __name__)


@public_bp.get("/api/categories")
def categories():
    items = db.session.execute(
        select(ServiceCategory)
        .where(ServiceCategory.is_active.is_(True))
        .order_by(ServiceCategory.sort_order)
    ).scalars().all()

    return jsonify([
        {
            "id": item.id,
            "name": item.name,
            "slug": item.slug,
            "description": item.description
        }
        for item in items
    ])


@public_bp.get("/api/services")
def services():
    items = db.session.execute(
        select(Service)
        .join(ServiceCategory)
        .where(
            Service.is_active.is_(True),
            ServiceCategory.is_active.is_(True)
        )
        .order_by(Service.name)
    ).scalars().all()

    return jsonify([
        {
            "id": item.id,
            "name": item.name,
            "slug": item.slug,
            "category": item.category.name,
            "description": item.description,
            "deliverables": item.deliverables,
            "pricing_type": item.pricing_type,
            "starting_price": (
                str(item.starting_price)
                if item.starting_price is not None else None
            ),
            "currency": item.currency,
            "turnaround_days": item.turnaround_days
        }
        for item in items
    ])


@public_bp.get("/api/services/<slug>")
def service_detail(slug):
    item = db.session.execute(
        select(Service).where(
            Service.slug == slug,
            Service.is_active.is_(True)
        )
    ).scalar_one_or_none()

    if item is None or not item.category.is_active:
        return jsonify({"error": "Service not found"}), 404

    return jsonify({
        "id": item.id,
        "name": item.name,
        "slug": item.slug,
        "category": item.category.name,
        "description": item.description,
        "deliverables": item.deliverables,
        "pricing_type": item.pricing_type,
        "starting_price": (
            str(item.starting_price)
            if item.starting_price is not None else None
        ),
        "currency": item.currency,
        "turnaround_days": item.turnaround_days
    })


# ==========================================
# PUBLIC PORTFOLIO
# ==========================================

@public_bp.get("/api/portfolio")
def portfolio():
    items = db.session.execute(
        select(PortfolioItem)
        .where(PortfolioItem.is_public.is_(True))
        .order_by(PortfolioItem.created_at.desc())
    ).scalars().all()

    return jsonify([
        {
            "id": item.id,
            "title": item.title,
            "summary": item.summary,
            "project_url": item.project_url,
            "image_path": item.image_path,
            "status": item.status
        }
        for item in items
    ])


# ==========================================
# INQUIRY SUBMISSION
# ==========================================

@public_bp.post("/api/inquiries")
def submit_inquiry():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        data = request.form.to_dict()

    if data.get("website"):
        return jsonify({"error": "Invalid submission"}), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    country = str(data.get("country", "")).strip()
    preferred_contact = str(
        data.get("preferred_contact", "")
    ).strip()
    contact_value = str(
        data.get("contact_value", "")
    ).strip()
    description = str(
        data.get("project_description", "")
    ).strip()

    if not name or len(name) > 160:
        return jsonify({"error": "Enter a valid name"}), 400

    if len(email) > 255 or len(contact_value) > 255:
        return jsonify({
            "error": "Contact information is too long"
        }), 400

    if not email and not contact_value:
        return jsonify({
            "error": "Provide an email or contact method"
        }), 400

    if not description or len(description) > 10000:
        return jsonify({
            "error": "Project description is required (maximum 10000 characters)"
        }), 400

    service_id = data.get("service_id")

    if service_id not in (None, ""):
        try:
            service_id = int(service_id)
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid service"}), 400

        service = db.session.get(Service, service_id)

        if service is None or not service.is_active:
            return jsonify({"error": "Service not found"}), 404
    else:
        service_id = None

    client = Client(
        name=name,
        email=email or None,
        country=country[:100] or None,
        preferred_contact=preferred_contact[:40] or None,
        contact_value=contact_value or None
    )

    inquiry = Inquiry(
        reference_code="MW-" + secrets.token_hex(6).upper(),
        client=client,
        service_id=service_id,
        project_description=description,
        status="new"
    )

    try:
        db.session.add(inquiry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to save inquiry"
        }), 500

    return jsonify({
        "message": "Inquiry received successfully",
        "reference_code": inquiry.reference_code
    }), 201
