
"""Midnight Work - Service Catalogue Seeder
Run from the project root:
    python seed_services.py

Inserts or updates services. Does not delete or reset database records.
All prices are starting prices in INR.
"""

from decimal import Decimal
import re

from midnight_work import create_app, db
from midnight_work.models import Service, ServiceCategory

# (category slug, service name, price, billing unit, scope)
SERVICES = [
    # 1. Writing & Communication
    ("writing-communication", "Content writing", 500, "per 500 words", "General-purpose original content."),
    ("writing-communication", "Articles and blog posts", 700, "per 500 words", "One researched article or blog post."),
    ("writing-communication", "Website content", 700, "per page", "One standard website page, up to 500 words."),
    ("writing-communication", "Copywriting", 800, "per page", "One short sales or promotional page."),
    ("writing-communication", "SEO writing", 800, "per 500 words", "Basic search-focused writing; no ranking guarantee."),
    ("writing-communication", "Product descriptions", 150, "per product", "One concise product description."),
    ("writing-communication", "Social media captions", 300, "per 5 captions", "Five short captions with basic hashtags."),
    ("writing-communication", "Creative writing", 500, "per 500 words", "One original creative-writing piece."),
    ("writing-communication", "Scriptwriting", 600, "per short script", "One short-form script up to 60 seconds."),
    ("writing-communication", "Proofreading and editing", 250, "per 1,000 words", "Proofreading and light editing."),
    ("writing-communication", "Technical writing", 900, "per page", "One straightforward technical documentation page."),
    ("writing-communication", "Research-based reports", 1500, "per report", "A short report with sources and findings."),
    ("writing-communication", "Resume and profile writing", 600, "per resume", "One entry-level resume or profile rewrite."),

    # 2. Investigation & Digital Intelligence
    ("investigation-digital-intelligence", "OSINT research", 1500, "per report", "Lawful open-source research using publicly available information only."),
    ("investigation-digital-intelligence", "Public-record research", 1000, "per report", "Collection and organization of accessible public records."),
    ("investigation-digital-intelligence", "Digital-footprint research", 1200, "per report", "Review of publicly visible online presence only."),
    ("investigation-digital-intelligence", "Business background research", 1500, "per report", "Basic public-source business background summary."),
    ("investigation-digital-intelligence", "Website and online identity research", 1000, "per report", "Review of public website and online identity information."),
    ("investigation-digital-intelligence", "Scam and fraud-related public information research", 1500, "per report", "Public warning-sign research; not legal advice."),
    ("investigation-digital-intelligence", "Evidence organization", 700, "per case", "Organize client-provided lawful materials into a structured index."),
    ("investigation-digital-intelligence", "Case documentation", 800, "per document", "Prepare a factual document from supplied information."),
    ("investigation-digital-intelligence", "Information verification", 500, "per task", "Verify a small set of claims against accessible sources."),
    ("investigation-digital-intelligence", "Investigative reporting", 1500, "per report", "A sourced public-interest research report; no covert activity."),

    # 3. Web Development & Technology
    ("web-development-technology", "Website development", 5000, "per basic website", "Responsive website up to four pages, with agreed scope."),
    ("web-development-technology", "Portfolio websites", 3500, "per website", "Basic responsive portfolio website up to three pages."),
    ("web-development-technology", "Business websites", 6000, "per website", "Basic responsive business website up to five pages."),
    ("web-development-technology", "Landing pages", 2500, "per page", "One responsive landing page."),
    ("web-development-technology", "Flask applications", 4000, "per prototype", "Small Flask application prototype."),
    ("web-development-technology", "Python development", 800, "per task", "Small, clearly scoped Python script or code change."),
    ("web-development-technology", "API integration", 1000, "per integration", "One straightforward API integration; third-party fees excluded."),
    ("web-development-technology", "Web automation", 1500, "per workflow", "One small permitted web workflow automation."),
    ("web-development-technology", "Backend development", 2000, "per module", "One small backend feature or module."),
    ("web-development-technology", "Database setup and integration", 1000, "per setup", "Basic database setup and one simple integration."),
    ("web-development-technology", "Bug fixing and debugging", 500, "per issue", "One small reproducible bug."),
    ("web-development-technology", "Website maintenance", 1000, "per month", "Basic maintenance for a small site; hosting excluded."),

    # 4. Graphic Design & Creative
    ("graphic-design-creative", "Logo design", 700, "per logo", "Simple logo concept with limited revisions."),
    ("graphic-design-creative", "Brand identity", 2000, "per starter package", "Basic logo treatment, colour palette and typography direction."),
    ("graphic-design-creative", "Business graphics", 400, "per design", "One simple business graphic."),
    ("graphic-design-creative", "Posters and banners", 400, "per design", "One standard digital poster or banner."),
    ("graphic-design-creative", "Social media graphics", 250, "per design", "One static social media graphic."),
    ("graphic-design-creative", "Photoshop editing", 200, "per image", "Basic retouching or adjustment of one image."),
    ("graphic-design-creative", "Photo manipulation", 300, "per image", "One basic composite using supplied images."),
    ("graphic-design-creative", "Digital artwork", 700, "per artwork", "Simple digital artwork; complex work quoted separately."),
    ("graphic-design-creative", "UI and visual design", 1000, "per screen", "One basic app or website screen mock-up."),
    ("graphic-design-creative", "Presentations", 500, "per presentation", "A simple presentation of up to five slides."),

    # 5. Social Media Management
    ("social-media-management", "Instagram management", 3000, "per month", "One platform, up to eight posts/captions monthly."),
    ("social-media-management", "Facebook management", 2500, "per month", "One platform, up to eight posts/captions monthly."),
    ("social-media-management", "LinkedIn management", 3000, "per month", "One profile/page, up to eight posts monthly."),
    ("social-media-management", "YouTube channel support", 2000, "per month", "Basic upload support, titles and descriptions for up to four videos."),
    ("social-media-management", "Content planning and calendars", 800, "per calendar", "One monthly content calendar for one platform."),
    ("social-media-management", "Social media optimization", 700, "per profile", "Basic profile and bio optimization."),
    ("social-media-management", "Audience research", 800, "per report", "Basic audience and content-interest research."),
    ("social-media-management", "Social media strategy", 1000, "per strategy", "A concise starter strategy for one platform."),
    ("social-media-management", "Engagement management", 1500, "per month", "Limited comment/message monitoring with agreed boundaries."),

    # 6. AI & Automation
    ("ai-automation", "Custom AI assistants", 3000, "per prototype", "Basic AI assistant prototype; API usage and hosting excluded."),
    ("ai-automation", "Chatbot development", 3000, "per chatbot", "Basic FAQ chatbot prototype; API and hosting costs excluded."),
    ("ai-automation", "AI integrations", 1500, "per integration", "One simple AI API integration; usage fees excluded."),
    ("ai-automation", "Workflow automation", 2000, "per workflow", "One small workflow with agreed inputs and outputs."),
    ("ai-automation", "Business automation", 3000, "per project", "Small business process automation prototype."),
    ("ai-automation", "AI content workflows", 1500, "per workflow", "Repeatable AI-assisted workflow with human review."),
    ("ai-automation", "API-powered applications", 3000, "per prototype", "Small API-powered application prototype."),
    ("ai-automation", "AI research tools", 2500, "per prototype", "Basic research-assistant prototype using permitted sources."),
    ("ai-automation", "Intelligent information systems", 4000, "per prototype", "Small information-organizing prototype."),

    # 7. Research & Analysis
    ("research-analysis", "Market research", 1500, "per report", "Starter research using accessible sources; no field surveys."),
    ("research-analysis", "Competitor research", 1000, "per report", "Comparison of up to three competitors using public information."),
    ("research-analysis", "Business research", 1200, "per report", "Basic research brief on one business topic."),
    ("research-analysis", "Product research", 800, "per report", "Comparison of up to five products using public information."),
    ("research-analysis", "Academic research assistance", 800, "per task", "Research organization and explanation; no academic misconduct."),
    ("research-analysis", "Data collection and organization", 500, "per task", "Small agreed dataset from permitted sources."),
    ("research-analysis", "Information analysis", 800, "per report", "Basic analysis and summary of supplied or public information."),
    ("research-analysis", "Industry research", 1500, "per report", "Starter overview of one industry segment."),
    ("research-analysis", "Research reports", 1500, "per report", "Structured report with sources and key findings."),

    # 8. Photography & Media
    ("photography-media", "Product photography", 500, "per basic set", "Editing and arrangement of client-provided product photos; shoot excluded."),
    ("photography-media", "Business photography", 800, "per basic set", "Editing client-provided business photos; on-location shoot quoted separately."),
    ("photography-media", "Photo editing and enhancement", 150, "per image", "Basic colour, crop and light correction."),
    ("photography-media", "Video editing", 700, "per video", "Basic edit of supplied footage up to 60 seconds."),
    ("photography-media", "Reels and short videos", 500, "per reel", "Basic short-form edit up to 30 seconds."),
    ("photography-media", "Promotional videos", 1500, "per video", "Simple promotional edit up to 60 seconds."),
    ("photography-media", "Thumbnails", 250, "per thumbnail", "One basic video or social thumbnail."),
    ("photography-media", "Digital media content", 500, "per project", "One small digital media asset or content package."),
    ("photography-media", "Creative storytelling", 700, "per project", "One short visual or written storytelling concept."),

    # 9. Psychology & Philosophy
    ("psychology-philosophy", "Human behaviour analysis", 800, "per research report", "Educational topic research; not assessment of an individual."),
    ("psychology-philosophy", "Personality and behaviour research", 800, "per report", "Research on personality concepts; not diagnosis or profiling."),
    ("psychology-philosophy", "Social psychology research", 800, "per report", "Short educational research summary."),
    ("psychology-philosophy", "Motivation and decision-making research", 700, "per report", "Research summary on motivation or decision-making."),
    ("psychology-philosophy", "Psychological writing", 500, "per 500 words", "Educational psychology article or explainer."),
    ("psychology-philosophy", "Character psychology", 700, "per character", "Fictional-character analysis for creative projects."),
    ("psychology-philosophy", "Relationship and communication research", 800, "per report", "General educational research; not counselling."),
    ("psychology-philosophy", "Case-study writing", 800, "per case study", "Educational case study based on supplied or public material."),
    ("psychology-philosophy", "Self-reflection questionnaires", 500, "per questionnaire", "Non-clinical self-reflection questionnaire; not diagnostic."),
    ("psychology-philosophy", "Philosophical essays", 600, "per essay", "One short philosophical essay."),
    ("psychology-philosophy", "Existentialism and identity research", 700, "per report", "Short research report on an agreed topic."),
    ("psychology-philosophy", "Ethics and morality research", 700, "per report", "Short research summary on an ethics topic."),
    ("psychology-philosophy", "Critical thinking materials", 500, "per resource", "One concise critical-thinking learning resource."),
    ("psychology-philosophy", "Logic and reasoning materials", 500, "per resource", "One concise logic and reasoning resource."),
    ("psychology-philosophy", "Comparative philosophy", 800, "per report", "Compare two agreed philosophical ideas or traditions."),

    # 10. Education & Learning
    ("education-learning", "Custom study notes", 300, "per chapter", "Concise notes for one chapter using supplied material."),
    ("education-learning", "Chapter summaries", 250, "per chapter", "One concise chapter summary."),
    ("education-learning", "Topic explanations", 200, "per topic", "One beginner-friendly explanation of a topic."),
    ("education-learning", "Question and answer preparation", 300, "per set", "A small set of study questions and answers."),
    ("education-learning", "Revision notes", 250, "per chapter", "Compact revision notes for one chapter."),
    ("education-learning", "Study guides", 500, "per guide", "One structured study guide for a topic or chapter."),
    ("education-learning", "PDF learning materials", 400, "per PDF", "One simply formatted learning PDF."),
    ("education-learning", "Educational presentations", 500, "per presentation", "A simple presentation of up to five slides."),
    ("education-learning", "Educational articles", 500, "per article", "One short educational article."),
    ("education-learning", "Subject research", 700, "per topic", "A short source-based research brief."),
    ("education-learning", "Concept simplification", 200, "per topic", "Explain one concept in simple language."),
    ("education-learning", "Practice questions and quizzes", 300, "per set", "One small practice set or quiz."),
    ("education-learning", "Learning resources", 400, "per resource", "One concise learning resource."),
    ("education-learning", "Educational content creation", 500, "per project", "One small educational content item."),
]


def slugify(value):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value.lower())).strip("-")


def main():
    app = create_app()
    created = updated = 0

    with app.app_context():
        categories = {
            category.slug: category
            for category in ServiceCategory.query.all()
        }

        missing = sorted({
            row[0] for row in SERVICES
            if row[0] not in categories
        })

        if missing:
            raise RuntimeError(
                "Required categories are missing: "
                + ", ".join(missing)
                + ". No database changes were committed."
            )

        for category_slug, name, price, unit, scope in SERVICES:
            category = categories[category_slug]
            slug = slugify(name)
            service = Service.query.filter_by(slug=slug).first()

            description = (
                f"{scope} Starting price: ₹{price:,} {unit}. "
                "Final price depends on the agreed project scope."
            )

            deliverables = (
                f"Billing unit: {unit}. Included scope: {scope} "
                "Additional requirements are quoted separately."
            )

            if service is None:
                service = Service(
                    category_id=category.id,
                    name=name,
                    slug=slug,
                    description=description,
                    deliverables=deliverables,
                    pricing_type="starting_at",
                    starting_price=Decimal(str(price)),
                    currency="INR",
                    is_active=True,
                )
                db.session.add(service)
                created += 1
            else:
                service.category_id = category.id
                service.name = name
                service.description = description
                service.deliverables = deliverables
                service.pricing_type = "starting_at"
                service.starting_price = Decimal(str(price))
                service.currency = "INR"
                service.is_active = True
                updated += 1

        db.session.commit()

    print(
        f"Catalogue saved. Created: {created}; "
        f"updated: {updated}; total entries: {len(SERVICES)}."
    )
    print("No tables were dropped and no existing records were deleted.")


if __name__ == "__main__":
    main()
