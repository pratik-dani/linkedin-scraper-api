# LinkedIn Scraper API: 12 no-cookie LinkedIn scrapers on Apify

Get LinkedIn data over one API: people search, company search, Sales Navigator exports, profiles, companies, employees, posts, post search, comments and reactions. You don't need a LinkedIn account, cookies or a Sales Navigator seat, and there's no browser extension to install. Each scraper is an [Apify](https://apify.com/pratikdani) Actor. You can run it from the Apify Console with no code, or call it from Python, JavaScript, curl, Make, Zapier, n8n, Clay, or an AI agent over MCP.

This repo has copy-paste examples, an AI agent skill, and guides for all of them.

## The scrapers

### Find people and companies (lead lists)

| Scraper | What you give it | What you get |
|---|---|---|
| [LinkedIn People Search Scraper](https://apify.com/pratikdani/linkedin-people-search-scraper) | Filters: job title, seniority, function, location, industry, headcount, technologies, revenue, "changed jobs", ... | Up to 2,500 leads per search. Sales Navigator filters without Sales Navigator |
| [LinkedIn Company Search Scraper](https://apify.com/pratikdani/linkedin-company-search-scraper) | Filters: industry, HQ location, headcount, tech stack, revenue, hiring, funding | Up to 2,500 companies per search: ICP account lists |
| [Sales Navigator Search Scraper](https://apify.com/pratikdani/sales-navigator-search-scraper-no-cookies) | A Sales Navigator lead search URL | Every lead in the search (up to 2,500) |
| [Sales Navigator Company Search Scraper](https://apify.com/pratikdani/sales-navigator-company-search-scraper-no-cookies) | A Sales Navigator account search URL | Every account in the search |
| [LinkedIn Company Employees Scraper](https://apify.com/pratikdani/linkedin-company-employees-scraper) | Company URLs or domains (+ optional title filter) | Employees of each company |

### Enrich what you have

| Scraper | What you give it | What you get |
|---|---|---|
| [LinkedIn Profile Scraper](https://apify.com/pratikdani/linkedin-people-profile-scraper) | Profile URLs or usernames | Full profiles: experience, education, skills, followers, open-to-work |
| [LinkedIn Company Scraper](https://apify.com/pratikdani/linkedin-company-profile-scraper) | Company URLs, names or domains | Size, industry, website, HQ, specialties, funding |

### Content, engagement and intent

| Scraper | What you give it | What you get |
|---|---|---|
| [LinkedIn Post Search Scraper](https://apify.com/pratikdani/linkedin-post-search-scraper) | Keywords, boolean queries, hashtags, author filters | Matching posts, newest or most relevant first |
| [LinkedIn Profile Posts Scraper](https://apify.com/pratikdani/discover-linkedin-people-posts) | Profile URLs | Every post a person has published |
| [LinkedIn Company Posts Scraper](https://apify.com/pratikdani/discover-linkedin-company-posts) | Company page URLs | Every post a company page has published |
| [LinkedIn Post Comments Scraper](https://apify.com/pratikdani/linkedin-post-comments-scraper) | Post URLs | Comments with commenter name, headline and profile URL |
| [LinkedIn Post Reactions Scraper](https://apify.com/pratikdani/linkedin-post-reactions-scraper) | Post URLs | Everyone who liked or reacted, with headline and profile URL |

All 12 charge only for results returned. Searches that match nothing, and runs that fail, are free. Each one has a free tier, so you can try it on Apify's free plan.

## Quick start

1. Create a free Apify account and copy your API token from [Console → Settings → Integrations](https://console.apify.com/settings/integrations).
2. `pip install "apify-client>=3"` (Python) or `npm install apify-client` (Node.js).
3. Run any example in [`examples/`](examples) with `APIFY_TOKEN=... python examples/python/icp_lead_list.py`.

### Python

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("pratikdani/linkedin-people-search-scraper").call(run_input={
    "jobTitles": ["Head of Marketing", "VP Marketing"],
    "locations": ["United States"],
    "industries": ["Software Development"],
    "companyHeadcount": ["51-200", "201-500"],
    "maxResults": 100,
})
for lead in client.dataset(run.default_dataset_id).iterate_items():
    print(lead["full_name"], "|", lead["title"], "@", lead["company"], "|", lead["profile_url"])
```

### JavaScript

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const run = await client.actor('pratikdani/linkedin-company-search-scraper').call({
    industries: ['Software Development'],
    locations: ['Germany'],
    companyHeadcount: ['51-200'],
    hiringOnLinkedIn: true,
    maxResults: 100,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.table(items.map((c) => ({ name: c.company_name, size: c.employee_count_range, url: c.company_url })));
```

### curl (synchronous: results come back in the response)

```bash
curl -X POST "https://api.apify.com/v2/acts/pratikdani~linkedin-people-profile-scraper/run-sync-get-dataset-items?token=$APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"profiles": ["https://www.linkedin.com/in/williamhgates", "satyanadella"]}'
```

## Recipes

| Recipe | Scrapers chained | Example |
|---|---|---|
| Build an ICP lead list and enrich every lead | People Search → Profile Scraper | [`icp_lead_list.py`](examples/python/icp_lead_list.py) |
| Turn a viral post's likers and commenters into leads | Post Reactions + Post Comments | [`post_engagers_to_leads.py`](examples/python/post_engagers_to_leads.py) |
| Find buying-intent posts, then the people behind them | Post Search → Profile Scraper | [`intent_posts.py`](examples/python/intent_posts.py) |
| Account list → decision makers | Company Search → People Search | [`accounts_to_leads.mjs`](examples/javascript/accounts_to_leads.mjs) |

## Use from AI agents (MCP)

Every scraper is also a tool for Claude, ChatGPT, Cursor and any other MCP client, through the official Apify MCP server. Add this server URL to your client:

```text
https://mcp.apify.com?tools=pratikdani/linkedin-people-search-scraper,pratikdani/linkedin-company-search-scraper,pratikdani/linkedin-people-profile-scraper,pratikdani/linkedin-company-profile-scraper,pratikdani/linkedin-post-search-scraper
```

Claude Code:

```bash
claude mcp add apify-linkedin "https://mcp.apify.com?tools=pratikdani/linkedin-people-search-scraper,pratikdani/linkedin-people-profile-scraper" -t http
```

Then ask: *"Find 50 heads of marketing at 51–200 person SaaS companies in the US and summarise their backgrounds."*

For agents that call the Apify API directly, use the [agent skill](skills/linkedin-data/SKILL.md) in this repo. Copy `skills/linkedin-data/` into `~/.claude/skills/` (Claude Code) or into your agent's skill folder.

## Schedules and integrations

Save an input as an Apify **task**, add a **schedule** (daily, weekly or monthly), and connect an **integration**. Some examples:

- New-in-role leads every Monday: People Search with *Changed jobs recently* → Google Sheets
- Competitor posts every morning: Company Posts Scraper → Slack
- Engagers on your own posts every week: Post Reactions + Comments → HubSpot

## FAQ

**Do I need a LinkedIn account, cookies or Sales Navigator?**
No. None of the 12 scrapers log in to LinkedIn, so no account of yours is ever at risk.

**Why not use the official LinkedIn API?**
LinkedIn's API does not offer people search, company search, post search or engagement data to most developers, and its partner programs are closed. These scrapers return public LinkedIn data over a simple API.

**Is this an alternative to Sales Navigator, Apollo, PhantomBuster or Proxycurl?**
For getting LinkedIn data into your own tools, yes. You pay per result with no seat licence, and the data is fetched live rather than taken from a database snapshot. PhantomBuster-style tools need your LinkedIn session cookie; these don't.

**How much does it cost?**
You pay per result, and the price drops on higher Apify plans. See each scraper's Pricing tab. Every scraper has a free tier for testing.

**Is scraping LinkedIn legal?**
These scrapers collect publicly available data. You're responsible for using it in line with GDPR, CCPA and the laws that apply to you, including having a lawful basis for any outreach.

## Guides

- [How to build a LinkedIn lead list without Sales Navigator (2026)](articles/linkedin-lead-list-without-sales-navigator.md)

## License

The examples and the skill are MIT licensed. The scrapers themselves run on Apify.
