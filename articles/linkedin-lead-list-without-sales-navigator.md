# How to Build a LinkedIn Lead List Without Sales Navigator (2026 Guide)

*Find every head of marketing at 50–500 person SaaS companies in the US, or every CTO who changed jobs last quarter, and export them to a spreadsheet. No Sales Navigator seat, no LinkedIn login, no browser extension.*

---

LinkedIn is where B2B buyers keep their job titles up to date. That makes it the best source for a lead list. But getting a list *out* of LinkedIn is harder than it should be.

- **Sales Navigator** has excellent filters, but no export button. You can look at 2,500 leads, but you can't download them.
- **Browser extensions and "growth tools"** that export searches need your LinkedIn session cookie. They act as you, so if LinkedIn flags the activity, it's your account that gets restricted.
- **Contact databases** like Apollo or ZoomInfo are quick to search, but they're snapshots. Job titles go stale, people move, and you only find out when your email bounces.
- **LinkedIn's official API** doesn't offer people search to ordinary developers. The Sales Navigator APIs are limited to approved partners.

This guide shows a fourth way. You run Sales Navigator-style searches as an API, get live results from LinkedIn, and pay per lead. You don't need an account or cookies, and you can do it with or without code.

## What you'll need

- A free [Apify](https://apify.com) account. Apify is a marketplace of ready-made scrapers called "Actors". The free plan is enough to try everything below.
- The [LinkedIn People Search Scraper](https://apify.com/pratikdani/linkedin-people-search-scraper), which turns Sales Navigator's lead filters into a simple form.
- Optional: a Python or JavaScript environment, if you want to automate it.

## Step 1: Write down your ICP as filters

An ideal customer profile (ICP) only becomes a lead list once it's written as filters. Most good B2B ICPs combine three layers:

**Who the person is**
- Job title: "Head of Marketing", "VP Marketing", "CMO"
- Seniority: Director, Vice President, CXO
- Function: Marketing

**Where they work**
- Industry: Software Development
- Company headcount: 51–200, 201–500
- Technologies the company uses: HubSpot, Salesforce
- Annual revenue: from $10M to $100M

**Where and when**
- Location: United States (and perhaps *not* California, if another rep owns it)
- Signals: *changed jobs in the last 90 days* or *posted on LinkedIn in the last 30 days*

The signals are where LinkedIn data beats a static database. Someone who started a new role last month is reviewing their tools and budget right now. Someone who posted last week will probably see your connection request.

## Step 2: Run the search (no code)

Open the [LinkedIn People Search Scraper](https://apify.com/pratikdani/linkedin-people-search-scraper) and fill in the form:

| Field | Value |
|---|---|
| Job titles | `Head of Marketing`, `VP Marketing`, `CMO` |
| Locations | `United States`, `-California` |
| Company industries | `Software Development` |
| Company headcount | `51-200`, `201-500` |
| Changed jobs recently | ✅ |
| Max results per search | `200` |

A `-` in front of a value excludes it. `-California` keeps the US but drops everyone in California, and `-Intern` keeps interns out of a title search.

Press **Start**. A minute later you have a table of leads with name, current title, company, company ID, location, start date in the current role, tenure, and the LinkedIn profile URL. Export it as CSV or Excel, or send it straight to Google Sheets.

Each search returns up to 2,500 people, which is the same limit Sales Navigator sets. If your ICP is bigger than that, split it by location, headcount band or seniority and run the parts together (see Step 5).

If you mistype a value, such as a misspelled city, the search isn't run and isn't charged. The run log tells you which value LinkedIn didn't recognise.

## Step 3: Enrich the leads you care about

A search result gives you enough to qualify a lead. For personalisation, you want the full profile: experience, education, skills, the "About" section and follower count.

Send the `profile_url` column to the [LinkedIn Profile Scraper](https://apify.com/pratikdani/linkedin-people-profile-scraper). Here is the whole pipeline in Python:

```python
import os
from apify_client import ApifyClient  # pip install "apify-client>=3"

client = ApifyClient(os.environ["APIFY_TOKEN"])

search = client.actor("pratikdani/linkedin-people-search-scraper").call(run_input={
    "jobTitles": ["Head of Marketing", "VP Marketing", "CMO"],
    "locations": ["United States", "-California"],
    "industries": ["Software Development"],
    "companyHeadcount": ["51-200", "201-500"],
    "changedJobsRecently": True,
    "maxResults": 200,
})
leads = list(client.dataset(search.default_dataset_id).iterate_items())

profiles = client.actor("pratikdani/linkedin-people-profile-scraper").call(run_input={
    "profiles": [lead["profile_url"] for lead in leads],
})
for p in client.dataset(profiles.default_dataset_id).iterate_items():
    print(p["full_name"], "|", p["profile_headline"], "|", p["followers"], "followers")
```

A runnable version that writes a CSV is in the [GitHub repo](https://github.com/pratik-dani/linkedin-scraper-api/blob/main/examples/python/icp_lead_list.py).

## Step 4: Start from accounts instead of people (account-based)

If you sell account-first, build the account list first and then find the buying committee.

1. Use the [LinkedIn Company Search Scraper](https://apify.com/pratikdani/linkedin-company-search-scraper) to find companies by industry, headquarters location, headcount, tech stack and revenue. Add the two strongest buying signals LinkedIn shows: **hiring on LinkedIn** and **recent funding**.
2. Feed each company into a people search filtered by seniority and function. "VP or Director of Sales at each of these 25 accounts" is a single run.

```js
import { ApifyClient } from 'apify-client';
const client = new ApifyClient({ token: process.env.APIFY_TOKEN });
const runActor = async (id, input) => {
    const run = await client.actor(id).call(input);
    return (await client.dataset(run.defaultDatasetId).listItems()).items;
};

const accounts = await runActor('pratikdani/linkedin-company-search-scraper', {
    industries: ['Software Development'], locations: ['Germany'],
    companyHeadcount: ['51-200'], hiringOnLinkedIn: true, maxResults: 25,
});
const leads = await runActor('pratikdani/linkedin-people-search-scraper', {
    maxResults: 5,
    searches: accounts.map((a) => ({
        name: a.company_name, companyNames: [a.company_name],
        seniority: ['Vice President', 'Director', 'CXO'], functions: ['Sales'],
    })),
});
```

When I tested exactly this, 25 German software companies that were hiring gave 87 sales leaders, each tagged with their account, in about two minutes. ([Full script](https://github.com/pratik-dani/linkedin-scraper-api/blob/main/examples/javascript/accounts_to_leads.mjs).)

## Step 5: Run many ICPs at once

Agencies and RevOps teams rarely have just one ICP. The *Bulk searches* field takes a list:

```json
{
  "maxResults": 500,
  "searches": [
    {"name": "US CTOs, Series A-B size", "jobTitles": ["CTO"], "locations": ["United States"], "companyHeadcount": ["11-50", "51-200"]},
    {"name": "UK VPs Sales", "jobTitles": ["VP Sales"], "locations": ["United Kingdom"]},
    {"name": "DACH HR leaders", "functions": ["Human Resources"], "seniority": ["Director", "Vice President"], "locations": ["Germany", "Austria", "Switzerland"]}
  ]
}
```

Every result carries a `search` column with the name of the ICP that found it, so the sheet sorts itself.

## Step 6: Put it on a schedule

A lead list loses value every week it isn't refreshed. On Apify:

1. Click **Save as a new task** on your configured input, one task per ICP.
2. Add a **schedule**. Weekly works well with *Changed jobs recently*: every Monday you get the people who are new in their roles.
3. Add an **integration** to Google Sheets, HubSpot, Slack, a webhook, Make, Zapier or n8n.

After that the list maintains itself.

## Other ways to find warm leads on LinkedIn

Filters find people who *fit*. Engagement finds people who are *interested*. Three more sources are worth adding:

- **People who liked or commented on a post** about your category, whether a competitor's launch or an influencer's take. Run the [Post Reactions Scraper](https://apify.com/pratikdani/linkedin-post-reactions-scraper) and the [Post Comments Scraper](https://apify.com/pratikdani/linkedin-post-comments-scraper) on the post URL. In my test, one popular post gave 387 unique people.
- **People asking for recommendations.** The [Post Search Scraper](https://apify.com/pratikdani/linkedin-post-search-scraper) accepts boolean queries, such as `("recommend" OR "looking for") AND (CRM OR "sales tool")`, sorted newest first.
- **Your target accounts' own posts.** The [Company Posts Scraper](https://apify.com/pratikdani/discover-linkedin-company-posts) shows what they announce: launches, hires, expansions.

## Using it from an AI agent

All of these scrapers work as tools for Claude, ChatGPT, Cursor or any other MCP client, through Apify's MCP server:

```text
https://mcp.apify.com?tools=pratikdani/linkedin-people-search-scraper,pratikdani/linkedin-people-profile-scraper
```

Then you can just ask: *"Find 30 heads of marketing at 51–200 person SaaS companies in New York who changed jobs recently, and draft a first line for each based on their profile."* The agent runs the search, enriches the profiles and writes the drafts.

## What it costs

You pay per lead returned. Searches that match nothing, or that are refused because of a mistyped value, cost nothing. The per-result price is on each scraper's Pricing tab and goes down on higher Apify plans. There's no seat licence and no annual contract. The free Apify plan includes a small allowance, so you can check the data before you pay.

## A note on compliance

These tools return publicly available LinkedIn profile information, and they never log in as you. You're still responsible for how you use the data. In the EU and UK that means a lawful basis (usually legitimate interest), a clear opt-out in your outreach, and not keeping personal data longer than you need it. Check the rules that apply where you operate.

## FAQ

**Can I export Sales Navigator search results?**
Not from Sales Navigator itself. If you already have a Sales Navigator search, paste its URL into the [Sales Navigator Search Scraper](https://apify.com/pratikdani/sales-navigator-search-scraper-no-cookies), which needs no cookies. If you don't have a seat, use the filters in the People Search Scraper.

**Will this get my LinkedIn account banned?**
No. Nothing runs through your account. There's no login, cookie or extension.

**Does it include email addresses?**
No. It returns LinkedIn data: names, titles, companies, locations and profile URLs. Add emails with your usual enrichment tool, using the name and company.

**How fresh is the data?**
Searches run live against LinkedIn at the moment you press Start, so titles and companies are current.

**How many leads per search?**
Up to 2,500, the same as Sales Navigator. Split bigger ICPs into parts.

---

*All code from this guide, plus more recipes and an agent skill, is on GitHub: [pratik-dani/linkedin-scraper-api](https://github.com/pratik-dani/linkedin-scraper-api).*
