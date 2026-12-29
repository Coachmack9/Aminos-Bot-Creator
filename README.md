# Client Onboarding Tool: AI Receptionist for Contractors

Enter a contractor's website and a short intake. Get a ready-to-deploy AI receptionist package in about 90 seconds.

## What you get (saved to `clients/<client-name>/`)
- `agent_prompt.txt`: platform-neutral voice agent system prompt (paste into ElevenLabs, Vapi or any builder), with the FAQs appended
- `faqs.txt`: 10 caller questions answered from the client's own site
- `owner_summary.md`: one page for the owner: what the receptionist does, what missed calls cost them, what happens next
- `brief.md`: the intake record
- `site_pages.txt`: the pages found on the site

Every client gets its own folder. `clients/` is git-ignored, so client data is never committed.

## What the prompt covers
24/7 and after-hours answering, missed-call capture, appointment booking, trade-specific emergency handling (gas, carbon monoxide, flooding and so on go to 911 first, other urgent jobs go to your escalation number), clear boundaries (no quoting, no diagnosing), and difficult-call handling. Prices, hours and availability are never invented: anything missing becomes "a team member will confirm".

## Run it
```bash
pip install -r requirements.txt
ant auth login            # or: export ANTHROPIC_API_KEY=...
streamlit run main.py
```
Uses `claude-opus-5-6`. That model needs 30-day data retention on your Anthropic account.

## Test it
```bash
pip install -r requirements-dev.txt
pytest
```

## Layout
`main.py` UI · `onboarding.py` pipeline · `crawler.py` site reading · `prompts.py` templates · `llm.py` Claude calls · `roi.py` missed-call math · `storage.py` per-client folders

Originally built for the Aminos contest (MIT license).
