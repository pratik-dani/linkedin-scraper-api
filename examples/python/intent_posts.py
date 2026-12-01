"""Find posts that signal buying intent, then pull the full profile of each author.

    pip install "apify-client>=3"
    APIFY_TOKEN=... python intent_posts.py

Boolean queries work: quotes for phrases, AND / OR / NOT.
"""
import os

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

posts_run = client.actor("pratikdani/linkedin-post-search-scraper").call(run_input={
    "searchQueries": ['("recommend" OR "looking for" OR "any suggestions") AND (CRM OR "sales tool")'],
    "sortBy": "date_posted",
    "datePosted": "past-month",
    "maxItems": 30,
})
posts = list(client.dataset(posts_run.default_dataset_id).iterate_items())
authors = sorted({(p.get("author") or {}).get("url") for p in posts} - {None})
print(f"{len(posts)} posts from {len(authors)} authors")

profiles_run = client.actor("pratikdani/linkedin-people-profile-scraper").call(run_input={"profiles": authors})
for p in client.dataset(profiles_run.default_dataset_id).iterate_items():
    print(f"{p.get('full_name')} | {p.get('job_title')} @ {p.get('current_company_name')} | {p.get('profile_link')}")
