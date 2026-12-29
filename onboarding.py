"""Builds a client's onboarding package: agent prompt, FAQ, owner summary and brief."""
import crawler
import llm
import prompts
import roi as roi_math


def collect_site(intake, log=lambda msg: None):
    """Read the client's key pages and list the rest of the site."""
    main_url = crawler.normalize_url(intake.get("website"))
    if not main_url:
        return {}, []
    extra = [u for u in (intake.get("extra_urls") or "").splitlines() if u.strip()]
    pages = crawler.scrape_pages([main_url, *extra], log)
    links = crawler.get_site_links(main_url, log)
    return pages, links


def build_package(intake, pages, links, log=lambda msg: None):
    """Generate every deliverable and return {filename: text}."""
    roi = roi_math.estimate_roi(
        intake.get("missed_calls_per_week"),
        intake.get("close_rate_pct"),
        intake.get("avg_job_value"),
    )
    roi_text = roi_math.format_roi(roi)

    log("Writing the AI receptionist prompt")
    agent_prompt = llm.ask(
        prompts.AGENT_PROMPT_INSTRUCTIONS,
        prompts.build_user_message(intake, pages),
    )

    log("Writing FAQs from the website")
    faqs = llm.ask(
        prompts.FAQ_INSTRUCTIONS,
        prompts.build_user_message(intake, pages),
    )

    log("Writing the owner summary")
    summary = llm.ask(
        prompts.SUMMARY_INSTRUCTIONS,
        prompts.build_user_message(
            intake,
            pages,
            extra="ROI ESTIMATE:\n" + (roi_text or "None provided."),
        ),
        max_tokens=3000,
    )

    knowledge = "\n".join(f"- {link}" for link in links) or "No pages found."
    full_prompt = f"{agent_prompt}\n\n---\nFREQUENTLY ASKED QUESTIONS\n\n{faqs}\n"
    return {
        "agent_prompt.txt": full_prompt,
        "faqs.txt": faqs,
        "owner_summary.md": summary,
        "brief.md": "# Intake brief\n\n" + prompts.format_brief(intake) + "\n",
        "site_pages.txt": knowledge,
    }
