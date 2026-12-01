"""Everyone who reacted to or commented on a LinkedIn post, as one de-duplicated lead list.

    pip install "apify-client>=3"
    APIFY_TOKEN=... python post_engagers_to_leads.py https://www.linkedin.com/feed/update/urn:li:activity:...

People who engage with a competitor's or an influencer's post about your
category are warm leads. Writes engagers.csv.
"""
import csv
import os
import sys

from apify_client import ApifyClient

post_url = sys.argv[1] if len(sys.argv) > 1 else "https://www.linkedin.com/feed/update/urn:li:activity:7528967346154254336"
client = ApifyClient(os.environ["APIFY_TOKEN"])

reactions = client.actor("pratikdani/linkedin-post-reactions-scraper").call(run_input={"postUrls": [post_url], "maxItems": 200})
comments = client.actor("pratikdani/linkedin-post-comments-scraper").call(run_input={"postUrls": [post_url], "maxItems": 200})

people = {}
for r in client.dataset(reactions.default_dataset_id).iterate_items():
    url = r.get("navigation_url")
    if url:
        people.setdefault(url, {"name": r.get("title"), "headline": r.get("subtitle"), "engagement": set()})["engagement"].add(r.get("reaction_type") or "reaction")
for c in client.dataset(comments.default_dataset_id).iterate_items():
    who = c.get("commenter") or {}
    url = who.get("navigation_url")
    if url:
        people.setdefault(url, {"name": who.get("title"), "headline": who.get("subtitle"), "engagement": set()})["engagement"].add("comment")

with open("engagers.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["name", "headline", "engagement", "profile"])
    for url, p in people.items():
        writer.writerow([p["name"], p["headline"], "+".join(sorted(p["engagement"])), url])
print(f"{len(people)} unique people saved to engagers.csv")
