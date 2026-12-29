"""Build a client package from an intake JSON file, no UI.

Usage: python run_intake.py examples/asap-drains.json
Saves to clients/<client-name>/ and prints the three client-facing files.
"""
import json
import sys

import llm
import onboarding
import storage


def main(path):
    with open(path, encoding="utf-8") as fh:
        intake = json.load(fh)
    pages, links = onboarding.collect_site(intake, print)
    if not pages:
        print("Warning: could not read the website; using the intake only.")
    files = onboarding.build_package(intake, pages, links, print)
    folder = storage.save_package(intake["business_name"], files)
    print(f"\nSaved to {folder}\n")
    for name in ("agent_prompt.txt", "faqs.txt", "owner_summary.md"):
        print("=" * 70, f"\n{name}\n", "=" * 70, "\n" + files[name] + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        main(sys.argv[1])
    except llm.GenerationError as exc:
        sys.exit(f"Error: {exc}")
