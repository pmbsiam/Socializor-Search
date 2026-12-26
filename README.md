# Socializor Search

Google-inspired independent web search prototype with a Next.js UI, Telegram-backed content and index channels, and GitHub Actions crawling automation.

## Architecture
- Channel 1: full extracted page records.
- Channel 2: compact searchable records (IDs, URL, title, description, domain, category, crawl time).
- GitHub Actions: scheduled and manual crawler.
- Next.js API: server-side Telegram MTProto index lookup.

## GitHub Actions secrets
Add TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_BOT_TOKEN, TELEGRAM_CONTENT_CHANNEL_ID, and TELEGRAM_INDEX_CHANNEL_ID under repository Settings > Secrets and variables > Actions.

## Vercel environment variables
Add TELEGRAM_API_ID, TELEGRAM_API_HASH, TELEGRAM_SESSION_STRING, and TELEGRAM_INDEX_CHANNEL_ID to Production. The session string is an additional private credential for an account that can read the index channel; API ID/hash alone do not authorize channel-history access. Never publish credentials or commit them to Git.

## Setup
1. Create two Telegram channels and add the bot as administrator with permission to post.
2. Add the five GitHub secrets.
3. Add the four Vercel variables and redeploy.
4. Set repository variable SEED_URLS to comma-separated seed URLs; MAX_PAGES_PER_RUN is optional (1–100).
5. Run Actions > Crawl and index web pages > Run workflow.

Crawler fetches HTTP(S) HTML only, checks robots.txt, blocks non-public IP destinations, caps page size and run size, and does not follow redirects. Respect site terms and crawl limits.

## Local development
Run npm install, copy .env.example to .env.local, then npm run dev. Health endpoint: /api/health. Search requires a configured MTProto session and index channel.

This is an initial foundation, not a Google-scale index yet. A dedicated search database will be appropriate as the index grows.
