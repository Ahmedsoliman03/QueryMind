"""Generate a 1,000-item GymSpot business dataset PDF across 3 pure-business sectors."""

import sys
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

OUTPUT_PDF = Path(__file__).resolve().parent.parent / "data" / "gymspot_business_dataset.pdf"

CITIES_AREAS = [
    ("Cairo", "Nasr City"), ("Cairo", "Maadi"), ("Cairo", "New Cairo"),
    ("Cairo", "Zamalek"), ("Cairo", "Heliopolis"), ("Giza", "Dokki"),
    ("Giza", "Sheikh Zayed"), ("Giza", "6th of October"), ("Alexandria", "Smouha"),
    ("Alexandria", "Stanley"), ("Amman", "Abdoun"), ("Amman", "Khalda"),
    ("Amman", "Sweifieh"), ("Irbid", "University Street"), ("Dubai", "Marina"),
]

GYM_SPECIALTIES = [
    "Bodybuilding & Hypertrophy", "CrossFit & Functional Training", "Powerlifting",
    "Calisthenics", "Boxing & Kickboxing", "Women-Only Fitness",
    "Swimming & Aqua Aerobics", "Yoga & Pilates", "HIIT & Conditioning",
    "Rehabilitation & Mobility",
]

COACH_TIERS = ["Standard Coach", "Senior Coach", "Master Trainer", "Elite Specialist"]

MUSCLE_GROUPS = [
    ("Chest", "Front", ["Bench Press", "Incline Dumbbell Press", "Push-ups"]),
    ("Abs", "Front", ["Crunches", "Hanging Leg Raise", "Plank"]),
    ("Biceps", "Front", ["Barbell Curl", "Hammer Curl", "Incline Biceps Cable Curls"]),
    ("Forearms", "Front", ["Farmer's Walk", "Reverse Curl", "Wrist Curl"]),
    ("Quads", "Front", ["Squat", "Leg Press Machine", "Lunges"]),
    ("Shoulders", "Front", ["Overhead Press", "Lateral Raise", "Front Raise"]),
    ("Back", "Back", ["Lat Pulldown", "Pull-ups", "T-Bar Machine"]),
    ("Calves", "Back", ["Standing Calf Raise", "Seated Calf Raise", "Jump Rope"]),
    ("Glutes", "Back", ["Hip Thrust", "Glute Bridge", "Romanian Deadlift"]),
    ("Hamstrings", "Back", ["Leg Curl", "Romanian Deadlift", "Good Mornings"]),
    ("Traps", "Back", ["Face Pull", "Shrugs", "Rack Pulls"]),
    ("Triceps", "Back", ["Rope Pushdown", "Overhead Extension", "Triceps Dips"]),
]

PLAN_DURATIONS = ["1 Month", "3 Months", "6 Months", "12 Months"]
BAN_DURATIONS = ["24 hours", "48 hours", "7 days", "30 days", "365 days", "permanent"]
MEDIA_FORMATS = ["JPG", "JPEG", "PNG", "WEBP", "GIF"]


def build_sector_1_items() -> list[tuple[str, str]]:
    """350 items for gyms_coaches_marketplace."""
    items: list[tuple[str, str]] = []
    core_facts = [
        "GymSpot requires both Gyms and Coaches to submit an Access Request before activating a business account, ensuring marketplace quality and trust.",
        "Every GymSpot Access Request transitions through three lifecycle states: pending review, approved with an 8-character invite code, or rejected with a documented reason.",
        "When applying for access, Gyms and Coaches choose their preferred communication channel—either Email or WhatsApp—to receive their approval and invite code.",
        "Gym Access Requests require submitting the gym name, contact person, city, area, full street address, approximate member count, main photo, and a private business license image.",
        "Coach Access Requests require submitting full name, specializations, years of experience, current client count, bio description, profile photo, and private certification files.",
        "Once an Admin approves an Access Request, the system generates a unique 8-character invite code that can only be used once to activate the account.",
        "An approved invite code is permanently marked as used immediately after the Gym or Coach completes account activation.",
        "Gym business license images and Coach certification documents are stored in private, access-controlled storage rather than public media buckets.",
        "Gyms on GymSpot can showcase a main facility photo alongside a multi-image gallery highlighting equipment, training zones, and amenities.",
        "Both Coaches and Gyms can attach editable social media links (such as YouTube, Instagram, or TikTok) as structured platform-and-URL entries on their public profiles.",
        "Coaches can upload client transformation records showing before-and-after results, the client's name, and the transformation duration (such as 12 weeks).",
        "Gym Membership Plans include a plan title, duration, regular price, optional discounted sale price, and a bulleted list of included membership features.",
        "Coach Training Plans include a package name, duration, regular price, optional sale price, and a list of coaching deliverables such as weekly check-ins or custom meal plans.",
        "Clients browsing a Gym or Coach plan can click 'Get Started' to register plan interest, generating a qualified lead without requiring immediate online payment.",
        "GymSpot enforces a uniqueness rule on plan interest so each client can register interest only once per specific Gym plan or Coach plan.",
        "Gyms can publish coaching job vacancies directly on the GymSpot Jobs Board with a title, location, job description, salary range, specialization tags, and an optional banner image.",
        "Gym job postings support two statuses—open and closed—and Gyms can close a filled vacancy (recording a closed timestamp) or reopen it later.",
        "Coaches can bookmark interesting job postings using the Saved Jobs feature to review and apply later.",
        "When applying for a Gym job, a Coach submits their full name, email, WhatsApp number, a short headline, and a private CV file.",
        "GymSpot limits each Coach to a single application per job posting to prevent duplicate spam applications.",
        "When a Gym opens a Coach's submitted CV, GymSpot automatically marks the application as CV-viewed and records the exact timestamp.",
        "Job postings track share counts so Gyms can measure how widely their coaching opportunities are circulated.",
        "Coaches can list multiple specializations on their profile to match with clients and gyms seeking specific training styles.",
        "Rejected Gym or Coach Access Requests always store an explicit rejection reason so applicants understand why verification failed.",
        "Existing verified Gyms and Coaches can share their personal invitation promo code with new Gym or Coach applicants during the Access Request step.",
    ]
    for fact in core_facts:
        items.append(("gyms_coaches_marketplace", fact))

    # Generate rich scenario items up to 350
    idx = 0
    while len(items) < 350:
        city, area = CITIES_AREAS[idx % len(CITIES_AREAS)]
        spec = GYM_SPECIALTIES[idx % len(GYM_SPECIALTIES)]
        tier = COACH_TIERS[idx % len(COACH_TIERS)]
        dur = PLAN_DURATIONS[idx % len(PLAN_DURATIONS)]
        mode = idx % 7
        if mode == 0:
            text = f"In {city} ({area}), a Gym specializing in {spec} can publish a {dur} membership plan with both a standard price and a promotional sale price to attract local members."
        elif mode == 1:
            text = f"A {tier} specializing in {spec} in {city} ({area}) can showcase verified certifications and client transformation photos to stand out in local search results."
        elif mode == 2:
            text = f"Gyms located in {city}, {area} hiring for {spec} roles post open positions with salary details and receive structured Coach applications including WhatsApp contact and private CVs."
        elif mode == 3:
            text = f"When a Coach in {city} applies to a {spec} job in {area}, the Gym sees the Coach's headline and can review their CV, triggering a CV-viewed status update."
        elif mode == 4:
            text = f"Clients in {area}, {city} comparing {dur} {spec} plans can click Get Started on a Coach or Gym plan to send a direct lead notification to the provider."
        elif mode == 5:
            text = f"A Gym in {city} ({area}) onboarding onto GymSpot submits its facility address, member count, {spec} focus, and commercial license for Admin verification before receiving an invite code."
        else:
            text = f"Coaches rated as {tier} in {city} ({area}) can offer {dur} coaching packages for {spec} and share their YouTube or Instagram profiles directly on their GymSpot page."
        items.append(("gyms_coaches_marketplace", text))
        idx += 1
    return items[:350]


def build_sector_2_items() -> list[tuple[str, str]]:
    """350 items for client_fitness_community."""
    items: list[tuple[str, str]] = []
    core_facts = [
        "Clients on GymSpot can discover and compare nearby Gyms and Coaches filtered by city, area, specialization, and available plans.",
        "GymSpot includes automatic location detection to help Clients quickly filter Gyms and Coaches in their current city and neighborhood.",
        "Clients can set a personal Body Analytics target weight (goal_weight in kg) and select a goal mode of either 'lose' weight or 'gain' weight.",
        "The Client Weight Tracker records dated weight entries (WeightLog) with a strict rule of one entry per calendar date; logging again on the same date updates that day's weight.",
        "GymSpot provides an Interactive Anatomical Body Map split into Front and Back views covering 12 major muscle groups.",
        "Each muscle group on the Body Map links to curated exercises with visual demonstrations, instructions, and targeted muscle details.",
        "The built-in Calorie and BMI Calculator helps Clients compute their Body Mass Index and daily caloric intake targets based on their fitness goals.",
        "Clients can export their Body Analytics and fitness calculations as shareable Fitness Reports in image or PDF format.",
        "GymSpot features a Nutrition Dashboard where users can create, view, edit, and cloud-sync structured meal and nutrition plans.",
        "The Community Feed allows members, Coaches, and Gyms to publish posts containing text and ordered image or video attachments.",
        "Community posts support Up and Down voting, nested comments with replies, and share tracking including WhatsApp share previews.",
        "Users can post 24-hour Stories with media previews, track the list of users who viewed their story, and delete stories anytime.",
        "Any user can report inappropriate Community posts, comments, or 24-hour Stories; reports move through pending, removed, or dismissed moderation states.",
        "Every GymSpot user has customizable Chat Settings controlling whether Clients, Coaches, and Gyms can message them directly (open) or must send a chat request first (request_required).",
        "Users can set their manual chat presence status to Online, Busy, or Offline, and watch real-time presence updates of contacts.",
        "Real-time WebSocket chat delivers instant new messages, message edits, message deletions, and live unread notification counts.",
        "Any user type (Client, Coach, or Gym) can block any other active user on GymSpot.",
        "Blocking a user is enforced bi-directionally across profile discovery, community posts, jobs and applications, chat, and notifications, and immediately deletes pending chat requests between the two users.",
        "Users can customize their notification preferences and mark individual notifications or all notifications as read.",
        "GymSpot includes a Share Preview system optimized for sharing Gym profiles, Coach profiles, jobs, and community posts on WhatsApp.",
    ]
    for fact in core_facts:
        items.append(("client_fitness_community", fact))

    idx = 0
    while len(items) < 350:
        muscle, side, exercises = MUSCLE_GROUPS[idx % len(MUSCLE_GROUPS)]
        ex_name = exercises[idx % len(exercises)]
        city, area = CITIES_AREAS[idx % len(CITIES_AREAS)]
        spec = GYM_SPECIALTIES[idx % len(GYM_SPECIALTIES)]
        mode = idx % 7
        if mode == 0:
            text = f"On the Interactive Body Map ({side} view), selecting the {muscle} muscle group highlights exercises such as {ex_name} with visual form guidance."
        elif mode == 1:
            text = f"Clients targeting {muscle} development can combine {ex_name} workouts from the Exercise Explorer with a customized nutrition plan in the Nutrition Dashboard."
        elif mode == 2:
            text = f"A Client in {city} ({area}) searching for {spec} can filter Gyms and Coaches by neighborhood and start a conversation based on the provider's chat access mode."
        elif mode == 3:
            text = f"When a Client logs a daily weight entry while tracking a 'lose' or 'gain' goal, Body Analytics updates the progress curve and ensures no duplicate entry exists for that date."
        elif mode == 4:
            text = f"In the GymSpot Community, a Coach sharing a {muscle} training tip featuring {ex_name} can receive upvotes, nested reply discussions, and WhatsApp shares."
        elif mode == 5:
            text = f"If a Client sets Chat Settings to request_required for Coaches, any Coach must wait for chat request approval before sending real-time messages."
        else:
            text = f"Clients using the Calorie and BMI Calculator can generate a downloadable PDF Fitness Report and attach it to their nutrition planning workflow."
        items.append(("client_fitness_community", text))
        idx += 1
    return items[:350]


def build_sector_3_items() -> list[tuple[str, str]]:
    """300 items for platform_governance."""
    items: list[tuple[str, str]] = []
    core_facts = [
        "GymSpot monetizes B2B providers through Platform Subscription Plans (PlatformPlan) separated into GYM and COACH plan types.",
        "Platform plans support configurable billing durations in months (with 0 representing unlimited/lifetime access), free trial days, standard pricing, and promotional sale pricing.",
        "Each Platform Plan attaches granular Feature entitlements (PlanFeature) specifying a daily usage limit and monthly usage limit, where -1 means unlimited and 0 means disabled.",
        "GymSpot tracks feature consumption per subscription on a daily basis using DailyFeatureUsage records to enforce plan quotas accurately.",
        "Platform subscriptions progress through four lifecycle states: TRIALING, ACTIVE, CANCELED, and EXPIRED, with optional auto-renewal.",
        "Subscribers can view their real-time feature usage dashboard, cancel subscriptions through a guided modal, and download PDF invoices.",
        "Platform Promo Codes can be configured to target GYM accounts, COACH accounts, or BOTH.",
        "Every approved Coach and Gym receives a unique owner-only promoCode for the GymSpot Referral Program.",
        "When a new Coach or Gym applicant submits an existing provider's promoCode as their invitationPromocode in an Access Request, a pending Referral record is created.",
        "A pending Referral converts to 'earned' only after the referred applicant activates their account using their approved invite code.",
        "Referral reward percentages (default 5.00%) and maximum discount caps per redemption (default 50.00%) are dynamically configurable globally in ReferralSettings.",
        "Admins can override global referral percentages and redemption caps for specific high-performing Coaches or Gyms via per-owner ReferralProgram settings.",
        "When a Coach or Gym redeems earned referral rewards against a platform plan, the discount is quoted, reserved, and then marked applied or cancelled.",
        "Authentication on GymSpot uses secure HttpOnly cookies rather than exposed client-side Bearer tokens.",
        "Standard email and phone registration requires OTP verification before account activation.",
        "Users signing in with Google OAuth complete registration through a dedicated completion flow using a temporary HttpOnly signup token without needing an OTP.",
        "GymSpot supports full bilingual localization in Arabic (ar) and English (en) across the web app, landing page, and error messages.",
        "Image uploads across profiles, access requests, jobs, and community posts are strictly restricted to safe web formats: JPG, JPEG, PNG, WEBP, and GIF.",
        "Unsafe image formats such as SVG are automatically rejected with a validation error listing allowed formats to prevent script-injection risks.",
        "Every successful profile update increments the editCount field on Client, Coach, and Gym profiles for audit visibility.",
        "Admins can issue manual user bans with exact durations—24 hours, 48 hours, 7 days, 30 days, 365 days—or permanent bans with a documented ban reason.",
        "Banned users are immediately blocked from logging in, refreshing tokens, calling authenticated API endpoints, and connecting to WebSocket chat.",
        "Community moderation uses soft-deletion so removed posts and comments retain an audit trail of who removed them, when, and why.",
        "Admins can clear bans on rehabilitated accounts, restoring normal login and WebSocket access.",
        "Superusers created on the backend automatically receive the 'admin' user_type role with full governance privileges.",
    ]
    for fact in core_facts:
        items.append(("platform_governance", fact))

    idx = 0
    while len(items) < 300:
        ban_dur = BAN_DURATIONS[idx % len(BAN_DURATIONS)]
        fmt = MEDIA_FORMATS[idx % len(MEDIA_FORMATS)]
        plan_type = "GYM" if idx % 2 == 0 else "COACH"
        tier = COACH_TIERS[idx % len(COACH_TIERS)]
        mode = idx % 6
        if mode == 0:
            text = f"For {plan_type} platform subscriptions, PlanFeature quotas enforce daily and monthly limits (unlimited at -1, disabled at 0) and log daily usage for billing transparency."
        elif mode == 1:
            text = f"If a {plan_type} account violates platform rules, an Admin can issue a {ban_dur} ban with a recorded ban_reason, immediately blocking API and WebSocket chat access."
        elif mode == 2:
            text = f"Uploading profile, job, or community images in {fmt} format passes GymSpot's safe media validation, whereas SVG uploads are blocked."
        elif mode == 3:
            text = f"When a {tier} refers a new {plan_type} applicant using their owner promoCode, the referral remains pending until the applicant activates their approved invite code."
        elif mode == 4:
            text = f"Subscribers on a {plan_type} platform plan in TRIALING or ACTIVE status can review feature usage metrics and download PDF invoices for their billing history."
        else:
            text = f"Global referral settings default to a 5.00% reward and 50.00% max redemption cap, but Admins can configure custom overrides for top {plan_type} partners."
        items.append(("platform_governance", text))
        idx += 1
    return items[:300]


def generate_pdf() -> None:
    OUTPUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    all_items = build_sector_1_items() + build_sector_2_items() + build_sector_3_items()
    assert len(all_items) == 1000, f"Expected 1000 items, got {len(all_items)}"

    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        leftMargin=1.5 * cm,
        rightMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
        title="GymSpot Business Knowledge Dataset (1,000 Items)",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle", parent=styles["Heading1"], fontSize=16, spaceAfter=10
    )
    sector_style = ParagraphStyle(
        "SectorHeader", parent=styles["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=6
    )
    item_style = ParagraphStyle(
        "ItemBody", parent=styles["Normal"], fontSize=9, leading=12, spaceAfter=5
    )

    story = [
        Paragraph("GymSpot Platform — Business Knowledge Dataset (1,000 Items)", title_style),
        Paragraph(
            "Sectors: gyms_coaches_marketplace (350) | client_fitness_community (350) | platform_governance (300)",
            styles["Normal"],
        ),
        Spacer(1, 10),
    ]

    current_sector = None
    for idx, (sector, content) in enumerate(all_items, start=1):
        if sector != current_sector:
            current_sector = sector
            story.append(Paragraph(f"=== SECTOR: {sector} ===", sector_style))
        item_line = f"[GS-{idx:04d}] [Sector: {sector}] {escape(content)}"
        story.append(Paragraph(item_line, item_style))

    doc.build(story)
    print(f"Generated {len(all_items)} items into {OUTPUT_PDF}")


if __name__ == "__main__":
    generate_pdf()
