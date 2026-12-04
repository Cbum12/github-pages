# MarginPilot — owner's operating guide

This is an **implemented prototype**, not a claim that a business is live or profitable. The free calculators run in the browser. Site deployment, seller onboarding, a downloadable paid product and optional free-tier AI setup require the owner's actions.

## Launch (one-time)
1. In Cloudflare **Workers & Pages**, create a **Pages** project, connect the GitHub repository \`Cbum12/github-pages\`, choose production branch \`main\`, set Framework **None**, leave Build command blank, and set output directory **marginpilot**. The resulting site gets a \`pages.dev\` address at no mandatory monthly charge within free limits. Confirm the deployment in Cloudflare. **Do not use GitHub Pages to host the commercial site** (prohibited by GitHub Pages policy).
2. Verify all three calculators with actual numbers and review the privacy page.
3. To sell a paid digital product, create a Payhip Free Forever listing and upload the finished private deliverable ZIP (never commit paid product files to this public repository). Connect the required payments/payout account. Payhip's free plan charges a percentage on sales, plus payment-processor costs. After upload, copy the real product URL into \`marginpilot/data/site.json\` → \`checkout_url\`, and set \`product_price\` to the Payhip listing price. Until the URL is present, no Buy button appears.
4. Set up your business identity, support contact, applicable tax/reporting, product-delivery policies, and necessary disclosures before collecting payments.

## How to operate and change the business
- \`data/site.json\`: edit product price, checkout URL, hero copy and business settings. You retain exclusive control of financial decisions.
- \`data/articles.json\`: the free educational content.
- \`index.html\`, \`app.js\`, \`styles.css\`: storefront appearance and calculators.
- \`agent/manager.py\`: bounded AI editor.
- \`tests/test_site.py\`: formula and editorial safety tests.
- Test: \`python -m unittest discover -s marginpilot/tests -v\`.

## Activate the AI editor
The website works without AI. The weekly scheduled manager runs each Monday at **14:22 UTC** via GitHub Actions, after merging the workflow into the main branch. It **does nothing** if \`GROQ_API_KEY\` is missing.

1. Create a free-tier Groq API key at \`https://console.groq.com\`. Verify the current free model/limits, and do not opt into a paid tier if a strict no-spend setup matters.
2. Go to GitHub repository **Settings → Secrets and variables → Actions → New repository secret**. Create \`GROQ_API_KEY\` there, never in the public repository or browser code.
3. Optionally add \`BUSINESS_METRICS_JSON\` as an Actions secret with **aggregate data only**, such as \`{"visitors":200,"checkout_clicks":8,"orders":2,"revenue_usd":58,"fees_usd":5,"other_costs_usd":0}\`. These numbers are examples, NOT real customer or financial results. You must gather actual metrics independently and respect privacy rules.
4. Check **Actions → MarginPilot AI manager** after a scheduled/manual run. Failures or unavailable free quotas leave the site unchanged. GitHub may disable schedules after prolonged repo inactivity.

### AI permissions and limits
- Can write **at most one** helpful educational guide per run (maximum 30 total), validated against a strict JSON schema and text filters.
- May adjust homepage headline/description every **28 days** only when manually provided real aggregate metrics contain **100+ visitors and 2+ orders**.
- May **not** change prices, checkout destinations, spending, code, website privacy, business accounts, customer communications, or run arbitrary model-generated programs. Changes are logged in Git history.
- Does not track visitors automatically. No measurement or AI performance claim is made without data. The prompt may send aggregate counts to the free AI provider; never supply personal information.

## Financial model and cost boundaries
**Goal:** positive sustainable net profit = collected revenue − refunds − selling/payment fees − operating costs.

- Cloudflare Pages: free hosted static site subject to provider limits, with no required custom domain.
- Public-repository standard GitHub Actions runners: currently free under GitHub's published terms.
- Groq: optional external free model tier, subject to changes and rate limits. No key = no AI calls.
- Payhip: currently Free Forever with **5% fee per paid sale**, plus separate payment processor fees. Sales and positive profit are not guaranteed.
- Other actual costs: taxes, refunds, legal/compliance work, software upgrades, ads, or any other expenses you choose to incur. This starter never initiates a purchase.

**The business remains pre-revenue until you deploy it, create and connect a real product checkout, and earn a sale.**
