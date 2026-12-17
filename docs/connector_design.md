# Task 3 - Connector design: Jira (sandbox project)

(Design only. The assessment allows "implement one connector or write its design".)

## What is pulled
Issues of one project: key, summary, description, status, updated time.

## Auth
Jira API token of a read-only account, stored in `.env` (never committed).

## Sync schedule
Celery beat, every 24 hours, plus a manual POST /ingest.

## last_synced_at logic
1. Read `last_synced_at` of the connector (empty on first run).
2. Query `project = KEY AND updated >= "<last_synced_at minus 5 minutes>"`, with pagination.
3. For each issue, hash the text. Same hash -> skip. Different -> re-chunk and re-embed.
4. Once a day compare all issue keys; remove chunks of deleted issues.
5. Save the new `last_synced_at` (run start time) only if the whole run succeeded.

## Metadata per chunk
source = jira:KEY-1, page_or_section = field name, created_date, last_synced_at, allowed_roles (from project mapping).

## Failures
Retry with backoff on 429/5xx. On failure keep the old data and old `last_synced_at`.
