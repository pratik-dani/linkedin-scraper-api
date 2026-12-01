---
name: linkedin-data
description: Get LinkedIn data (people search, company search, profiles, companies, employees, posts, post search, comments, reactions, Sales Navigator exports) through Apify Actors, with no LinkedIn account or cookies. Use when the user wants to find leads or companies on LinkedIn, enrich LinkedIn URLs, build lead or account lists, or analyse LinkedIn posts and engagement. Requires an APIFY_TOKEN environment variable.
---

# LinkedIn data via Apify

Every capability is an Apify Actor owned by `pratikdani`. Run one with a single HTTP call that returns the results as JSON:

```bash
curl -s -X POST "https://api.apify.com/v2/acts/pratikdani~<ACTOR>/run-sync-get-dataset-items?token=$APIFY_TOKEN" \
  -H "Content-Type: application/json" -d '<INPUT JSON>'
```

The synchronous call waits up to 5 minutes. For bigger jobs, start a run with `POST /v2/acts/pratikdani~<ACTOR>/runs`, poll `GET /v2/actor-runs/<runId>` until `status` is `SUCCEEDED`, then read `GET /v2/datasets/<defaultDatasetId>/items`.

If `APIFY_TOKEN` is not set, ask the user to create a token at https://console.apify.com/settings/integrations. Never print the token.

## Pick the Actor

| Goal | ACTOR | Minimal input |
|---|---|---|
| Leads matching an ICP (title, seniority, location, industry, headcount, ...) | `linkedin-people-search-scraper` | `{"jobTitles": ["CTO"], "locations": ["Germany"], "maxResults": 25}` |
| Companies matching an ICP (industry, location, headcount, tech, hiring, funding) | `linkedin-company-search-scraper` | `{"industries": ["Software Development"], "locations": ["France"], "maxResults": 25}` |
| Export a Sales Navigator lead search URL | `sales-navigator-search-scraper-no-cookies` | `{"searchUrls": ["https://www.linkedin.com/sales/search/people?query=..."], "maxResults": 100}` |
| Export a Sales Navigator account search URL | `sales-navigator-company-search-scraper-no-cookies` | `{"searchUrls": ["https://www.linkedin.com/sales/search/company?query=..."]}` |
| Full profiles from URLs or usernames | `linkedin-people-profile-scraper` | `{"profiles": ["https://www.linkedin.com/in/williamhgates"]}` |
| Company pages from URLs, names or domains | `linkedin-company-profile-scraper` | `{"companies": ["stripe.com"]}` |
| Employees of companies | `linkedin-company-employees-scraper` | `{"companies": ["hubspot.com"], "keywords": "marketing", "maxItems": 50}` |
| Posts by keyword / boolean query | `linkedin-post-search-scraper` | `{"searchQueries": ["\"series A\" AND fintech"], "sortBy": "date_posted", "datePosted": "past-week", "maxItems": 30}` |
| A person's posts | `discover-linkedin-people-posts` | `{"targetUrls": ["https://www.linkedin.com/in/satyanadella"], "maxPosts": 20}` |
| A company page's posts | `discover-linkedin-company-posts` | `{"targetUrls": ["https://www.linkedin.com/company/microsoft"], "maxPosts": 20}` |
| Comments on posts | `linkedin-post-comments-scraper` | `{"postUrls": ["https://www.linkedin.com/feed/update/urn:li:activity:..."], "maxItems": 100}` |
| Reactions / likes on posts | `linkedin-post-reactions-scraper` | `{"postUrls": ["https://www.linkedin.com/feed/update/urn:li:activity:..."], "maxItems": 100}` |

## Rules

- Every Actor charges per result, so always set `maxResults`, `maxItems` or `maxPosts` to what the user actually needs.
- People/company search: prefix a value with `-` to exclude it (`"-Intern"`). Seniority values: `CXO`, `Vice President`, `Director`, `Experienced Manager`, `Senior`, `Entry Level`, ... Headcount values: `1-10`, `11-50`, `51-200`, `201-500`, `501-1000`, `1001-5000`, `5001-10000`, `10001+`.
- Several ICPs in one run: `{"searches": [{"name": "US CTOs", "jobTitles": ["CTO"], "locations": ["United States"]}, ...], "maxResults": 25}`. Each result's `search` field holds the name.
- A search with a value LinkedIn doesn't recognise is refused before it runs, and it's free. Read the run's status message, then fix the value or set `"skipUnrecognizedValues": true`.
- Chain results by URL. Pass `profile_url` (people search), `navigation_url` (reactions), `commenter.navigation_url` (comments) or `author.url` (post search) to `linkedin-people-profile-scraper`. Pass `company_url` (company search) to `linkedin-company-profile-scraper`.
- No emails or phone numbers are returned. Don't promise them.

## Output fields (main ones)

- People search: `full_name`, `title`, `company`, `location`, `profile_url`, `started_on`, `tenure_months`, `open_link`
- Company search: `company_name`, `industry`, `employee_count`, `employee_count_range`, `company_url`, `description`
- Profile: `full_name`, `profile_headline`, `job_title`, `current_company_name`, `location`, `followers`, `experience`, `education`, `profile_link`
- Post search: `text`, `posted_date`, `author.full_name`, `author.headline`, `author.url`, `url`
