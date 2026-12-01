// Account list -> decision makers: find companies by ICP, then the VPs and
// heads of sales at those companies.
//
//   npm install apify-client
//   APIFY_TOKEN=... node accounts_to_leads.mjs
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

// 1. Target accounts: German software companies, 51-200 people, hiring now.
const accountsRun = await client.actor('pratikdani/linkedin-company-search-scraper').call({
    industries: ['Software Development'],
    locations: ['Germany'],
    companyHeadcount: ['51-200'],
    hiringOnLinkedIn: true,
    maxResults: 25,
});
const { items: accounts } = await client.dataset(accountsRun.defaultDatasetId).listItems();
console.log(`${accounts.length} accounts`);

// 2. Sales leaders at those accounts, in one bulk run (one search per company).
const leadsRun = await client.actor('pratikdani/linkedin-people-search-scraper').call({
    maxResults: 5,
    searches: accounts.map((a) => ({
        name: a.company_name,
        companyNames: [a.company_name],
        seniority: ['Vice President', 'Director', 'CXO'],
        functions: ['Sales'],
    })),
});
const { items: leads } = await client.dataset(leadsRun.defaultDatasetId).listItems();
console.table(leads.map((l) => ({ account: l.search, name: l.full_name, title: l.title, profile: l.profile_url })));
