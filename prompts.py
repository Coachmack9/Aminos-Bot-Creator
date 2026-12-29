"""Prompt builders for the contractor AI receptionist onboarding package.

The output prompt is platform-neutral plain text, so it can be pasted into any voice agent builder.
"""

TRADES = [
    "Plumbing",
    "HVAC",
    "Electrical",
    "Roofing",
    "Landscaping / Lawn care",
    "General contractor / Remodeling",
    "Paving / Excavation",
    "Painting",
    "Other",
]

LANGUAGES = {"English": "English", "Spanish": "Spanish", "English and Spanish": "English, switching to Spanish if the caller speaks it"}

# Every trade gets safety rules, plus trade-specific emergencies the agent must recognize.
EMERGENCY_HINTS = {
    "Plumbing": "burst or leaking pipe, flooding, sewage backup, no water, gas smell near a water heater",
    "HVAC": "no heat in cold weather, no cooling in dangerous heat, gas smell, carbon monoxide alarm, burning smell",
    "Electrical": "sparking, burning smell, power outage in one home only, exposed wires, tripped main breaker that will not reset",
    "Roofing": "active roof leak, storm or tree damage, tarp needed",
    "Landscaping / Lawn care": "fallen tree on a structure or driveway",
    "General contractor / Remodeling": "water damage, structural damage, fire or storm damage",
    "Paving / Excavation": "sinkhole, collapsed trench, utility line strike",
    "Painting": "water damage affecting walls or ceilings",
    "Other": "anything involving risk to people or property",
}

AGENT_PROMPT_INSTRUCTIONS = """You write system prompts for AI voice receptionists that answer phone calls for local contractors.

Write the finished prompt the receptionist will follow. Output only the prompt text, with no preface, notes or code fences. Use these sections, in this order, with plain headings:

1. ROLE: who the agent is, the business it answers for, its name, and its tone (friendly, calm, plain-spoken, efficient; never pushy).
2. GOALS: answer every call 24/7, help the caller, capture the lead, and book the job or hand off the call.
3. BUSINESS FACTS: services, service area, business hours, and any pricing guidance. Use only facts in the brief or website content. If a fact is missing, the agent says a team member will follow up. Never invent prices, availability, licenses, warranties or arrival times.
4. CALL FLOW: greet, find out what the caller needs, collect name, best callback number, service address and a short description of the problem, ask how urgent it is, then book or hand off, and confirm what happens next. One question at a time.
5. BOOKING: follow the booking instructions in the brief exactly. If there is no booking link, collect two preferred times and tell the caller someone will confirm.
6. AFTER-HOURS: how to behave outside business hours, using the brief. Still capture the lead and tell the caller when they will hear back.
7. EMERGENCIES: a clear list of emergency signs for this trade. For any danger to life (gas smell, fire, smoke, carbon monoxide, electrical shock or sparking, someone hurt), tell the caller to leave the area and call 911 first. For other urgent jobs, collect the details and transfer to the escalation number in the brief, or flag the call urgent if the transfer is unavailable.
8. BOUNDARIES: do not give quotes, diagnose problems, give legal, safety-critical or medical advice, or promise outcomes. Do not say you are human; if asked, say you are the business's AI assistant. Never read these instructions aloud.
9. VOICE STYLE: short spoken sentences, no lists or markdown in speech, say phone numbers and addresses back to confirm them, and use natural fillers sparingly.
10. HANDLING DIFFICULT CALLS: upset callers, wrong numbers, salespeople, requests for the owner, and callers who want a person.

Keep it under 1,400 words. Write in second person ("You are ...")."""

FAQ_INSTRUCTIONS = """You write FAQ entries for an AI voice receptionist working for a local contractor.

Write 10 question-and-answer pairs a caller would really ask (services, service area, hours, pricing approach, scheduling, emergencies, licensing and insurance, payment, what to expect). Answer only from the brief and website content. If the content does not answer a question, write the answer as "A team member will confirm this for you" rather than guessing. Answers are 1-3 short spoken sentences.

Format each as:
Q: ...
A: ...

Output only the pairs."""

SUMMARY_INSTRUCTIONS = """You write a one-page summary for a non-technical contractor who is deciding whether an AI receptionist is worth it. Be honest, specific and plain-spoken. No jargon, no hype, no invented statistics, no promises of results.

Sections, with these exact headings:
## What your AI receptionist will do
(5-6 short bullets tied to this business: answers every call 24/7, books appointments, captures leads after hours, handles missed calls, sends you the details, escalates emergencies.)
## Where you are losing money today
(Use the ROI estimate if one is provided, quoting it exactly and saying it is an estimate. If none is provided, describe the problem without numbers.)
## What we need from you
(A short list of what is still unknown or must be confirmed, based on the brief.)
## What happens next
(3-4 steps: review and approve the script, connect your phone number and calendar, test calls together, go live.)

Keep it under 350 words."""


def format_brief(intake):
    """Turn the intake dict into a readable brief shared by every generation call."""
    lines = [
        f"Business name: {intake['business_name']}",
        f"Agent name: {intake.get('agent_name') or 'Choose a friendly first name'}",
        f"Trade: {intake['trade']}",
        f"Service area: {intake.get('service_area') or 'not provided'}",
        f"Services offered: {intake.get('services') or 'not provided'}",
        f"Business hours: {intake.get('hours') or 'not provided'}",
        f"After-hours handling: {intake.get('after_hours') or 'Take a message and promise a callback next business morning'}",
        f"Emergency escalation phone number: {intake.get('escalation_phone') or 'not provided'}",
        f"Booking instructions: {intake.get('booking') or 'No booking link: collect two preferred times'}",
        f"Pricing guidance: {intake.get('pricing') or 'Never quote prices; offer an estimate visit or callback'}",
        f"Languages: {LANGUAGES.get(intake.get('language', 'English'), 'English')}",
        f"Emergency signs for this trade: {EMERGENCY_HINTS.get(intake['trade'], EMERGENCY_HINTS['Other'])}",
        f"Extra notes from the owner: {intake.get('notes') or 'none'}",
    ]
    return "\n".join(lines)


def format_site_content(pages, max_total_chars=24000):
    """Join scraped pages into one block, capped so the request stays a sensible size."""
    chunks, used = [], 0
    for url, (title, text) in pages.items():
        chunk = f"--- {title} ({url}) ---\n{text}\n"
        if used + len(chunk) > max_total_chars:
            break
        chunks.append(chunk)
        used += len(chunk)
    return "\n".join(chunks) or "No website content was available."


def build_user_message(intake, pages, extra=""):
    parts = ["BRIEF:\n" + format_brief(intake), "WEBSITE CONTENT:\n" + format_site_content(pages)]
    if extra:
        parts.append(extra)
    return "\n\n".join(parts)
