"""Build an ICP lead list from filters, then enrich every lead with its full profile.

    pip install "apify-client>=3"
    APIFY_TOKEN=... python icp_lead_list.py

Writes leads.csv. People Search finds the leads, then Profile Scraper adds
experience, education, skills and more for each one.
"""
import csv
import os

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

# 1. Find the people that match the ICP. Prefix a value with "-" to exclude it.
search = client.actor("pratikdani/linkedin-people-search-scraper").call(run_input={
    "jobTitles": ["Head of Marketing", "VP Marketing", "CMO"],
    "locations": ["United States", "-California"],
    "industries": ["Software Development"],
    "companyHeadcount": ["51-200", "201-500"],
    "maxResults": 50,
})
leads = list(client.dataset(search.default_dataset_id).iterate_items())
print(f"{len(leads)} leads found")

# 2. Full profile for each lead.
profiles_run = client.actor("pratikdani/linkedin-people-profile-scraper").call(run_input={
    "profiles": [lead["profile_url"] for lead in leads if lead.get("profile_url")],
})
profiles = list(client.dataset(profiles_run.default_dataset_id).iterate_items())
print(f"{len(profiles)} profiles enriched")

with open("leads.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "title", "company", "location", "headline", "followers", "profile"])
    by_name = {p.get("full_name"): p for p in profiles}
    for lead in leads:
        p = by_name.get(lead.get("full_name"), {})
        writer.writerow([lead.get("full_name"), lead.get("title"), lead.get("company"), lead.get("location"),
                         p.get("profile_headline"), p.get("followers"), lead.get("profile_url")])
print("saved leads.csv")
