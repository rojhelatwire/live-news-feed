# Rojhelat Wire live news monitor — no API key required

GitHub Actions requests a run every five minutes (UTC minute 02, 07, … 57).
Scheduled jobs may be delayed. No OpenAI API secret is passed to the workflow,
and it makes no paid AI API calls.

The workflow checks public, timestamped publisher RSS. It writes ONLY actual
new candidate source pairs (links, publisher, publication time) to the
`live-review-queue` branch, under `review-queue.json`. This branch is a draft
editorial review PR, not the live site feed. Never merge its review-queue file.
The existing hourly ChatGPT review task reads the candidate queue, checks
two genuinely independent sources and the existing feed, and only then
publishes corroborated original summaries in Sorani, Persian and English to
`feed.json` on main. Unverified candidate sources do not appear on the site.
The attempted event-driven subscription could not be connected; publication
remains on the existing hourly task. Candidate collection runs on the
five-minute GitHub schedule. No user secret setup is required.

The RSS monitor skips unrelated, old, same-publisher and common-wire
candidates, uses an actual-source heuristic, and avoids repeated pairs.
Neither the heuristic nor machine review guarantees accuracy; editors should
review published news. If no pair appears, no queue write or review event is
emitted. SHA checks reject concurrent writes. Ten deterministic unit tests
check sources, duplicates, validation, queue isolation and feed limits.

The older API-publisher implementation remains in `scripts/live_news.py`
for shared parsing utilities and tests, but it is no longer invoked by the
scheduled workflow, and no secret is required.
