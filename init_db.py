from midnight_work import create_app, db
from midnight_work.models import ServiceCategory, ContactChannel, PaymentMethod

CATEGORIES = [
    "Writing & Communication",
    "Investigation & Digital Intelligence",
    "Web Development & Technology",
    "Graphic Design & Creative",
    "Social Media Management",
    "AI & Automation",
    "Research & Analysis",
    "Photography & Media",
    "Psychology & Philosophy",
    "Education & Learning",
]

app = create_app()

with app.app_context():
    db.create_all()
    for order, name in enumerate(CATEGORIES, start=1):
        slug = name.lower().replace(" & ", "-").replace(" ", "-")
        if not ServiceCategory.query.filter_by(slug=slug).first():
            db.session.add(ServiceCategory(name=name, slug=slug, sort_order=order))

    channels = [
        ("WhatsApp", "https://wa.me/919119767200", True, 1),
        ("Email", "mailto:93tarun27@gmail.com", True, 2),
        ("Telegram", "https://t.me/", False, 3),
        ("LinkedIn", "https://www.linkedin.com/in/lunar-frost-b0534427a", True, 4),
    ]
    for name, destination, enabled, order in channels:
        if not ContactChannel.query.filter_by(name=name).first():
            db.session.add(ContactChannel(name=name, destination=destination, is_enabled=enabled, sort_order=order))

    for name in ["PayPal", "UPI / PhonePe", "Bank Transfer", "Other Gateway", "Cryptocurrency"]:
        if not PaymentMethod.query.filter_by(name=name).first():
            db.session.add(PaymentMethod(name=name, is_enabled=False))

    db.session.commit()
    print("Database initialized. 10 service categories and configurable contact/payment methods are ready.")
