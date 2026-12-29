"""Client onboarding tool: website + a short intake in, AI receptionist package out."""
import streamlit as st

import llm
import onboarding
import prompts
import storage

st.set_page_config(page_title="Client Onboarding", page_icon="📞")


def intake_form():
    with st.form("intake"):
        col1, col2 = st.columns(2)
        with col1:
            business_name = st.text_input("Business name *")
            trade = st.selectbox("Trade", prompts.TRADES)
            website = st.text_input("Website *", placeholder="smithplumbing.com")
            service_area = st.text_input("Service area", placeholder="Worcester and surrounding towns")
            services = st.text_area("Services offered", placeholder="Drain cleaning, water heaters, repipes...")
            hours = st.text_input("Business hours", placeholder="Mon-Fri 7am-5pm")
        with col2:
            agent_name = st.text_input("AI receptionist name", placeholder="Sarah")
            escalation_phone = st.text_input("Emergency escalation phone")
            booking = st.text_area("How should jobs be booked?", placeholder="Booking link, or 'two preferred times'")
            after_hours = st.text_area("After-hours handling", placeholder="Take details, urgent jobs go to the on-call phone")
            pricing = st.text_input("Pricing guidance", placeholder="No quotes; free estimates")
            language = st.selectbox("Languages", list(prompts.LANGUAGES))
        extra_urls = st.text_area("Other pages to read (one per line)")
        notes = st.text_area("Anything else the agent should know")

        st.markdown("**Optional: estimate what missed calls cost them**")
        c1, c2, c3 = st.columns(3)
        missed = c1.number_input("Missed calls per week", min_value=0, value=0)
        close_rate = c2.number_input("Close rate on calls (%)", min_value=0, max_value=100, value=0)
        job_value = c3.number_input("Average job value ($)", min_value=0, value=0)

        submitted = st.form_submit_button("Build onboarding package")

    if not submitted:
        return None
    if not business_name.strip() or not website.strip():
        st.error("Business name and website are required.")
        return None
    return {
        "business_name": business_name.strip(),
        "trade": trade,
        "website": website,
        "service_area": service_area,
        "services": services,
        "hours": hours,
        "agent_name": agent_name.strip(),
        "escalation_phone": escalation_phone,
        "booking": booking,
        "after_hours": after_hours,
        "pricing": pricing,
        "language": language,
        "extra_urls": extra_urls,
        "notes": notes,
        "missed_calls_per_week": missed,
        "close_rate_pct": close_rate,
        "avg_job_value": job_value,
    }


def show_package(files, folder):
    st.success(f"Saved to {folder}")
    tabs = st.tabs(["Agent prompt", "FAQs", "Owner summary", "Brief"])
    for tab, name in zip(tabs, ["agent_prompt.txt", "faqs.txt", "owner_summary.md", "brief.md"]):
        with tab:
            if name.endswith(".md"):
                st.markdown(files[name])
            else:
                st.text_area(name, files[name], height=420, label_visibility="collapsed")
    st.download_button("Download all (zip)", storage.zip_package(files), file_name=f"{folder.name}.zip")


def main():
    st.title("Client onboarding")
    st.caption("Website and a short intake in. A ready-to-deploy AI receptionist package out.")
    intake = intake_form()
    if not intake:
        return
    try:
        with st.status("Building package", expanded=True) as status:
            pages, links = onboarding.collect_site(intake, status.write)
            if not pages:
                st.warning("Could not read the website. The package will rely on the intake only.")
            files = onboarding.build_package(intake, pages, links, status.write)
            folder = storage.save_package(intake["business_name"], files)
            status.update(label="Done", state="complete")
    except (llm.GenerationError, ValueError) as exc:
        st.error(str(exc))
        return
    show_package(files, folder)


if __name__ == "__main__":
    main()
