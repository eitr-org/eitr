# Eitr Store ratings

The desktop reads a public snapshot from `https://download.eitr.info/store/ratings.json`.
The votes Worker owns only `download.eitr.info/store/vote`. Its cron runs every ten
minutes and writes only `store/ratings.json` in the existing downloads bucket.
The ISO counter retains its own Worker, routes, bucket keys, and database.

## Owner setup

1. From this directory, run `wrangler d1 create eitr-ratings`. Put the returned
   database ID into `wrangler.toml`. Keep the separate database binding `DB`.
2. Run `wrangler d1 execute eitr-ratings --remote --file=schema.sql` and
   `wrangler secret put RATING_SECRET`. Supply a unique random secret with at least
   32 random bytes, for example a value generated with `openssl rand -hex 32`.
   Keep the secret stable. Rotating it makes existing voters appear new, so old
   votes would remain in the totals without a way for their owners to update them.
3. Before exposing the route, create a free-plan WAF rate limiting rule for
   `http.host eq "download.eitr.info" and http.request.uri.path eq "/store/vote"`.
   Count by IP and block above 5 requests in 10 seconds. This upstream threshold
   gives a single continuously active IP less than half the shared daily Worker
   request budget under the nominal limit. Verify that the binding namespace ID
   is unique in the account. If the rate limiting binding is unavailable, remove
   its configuration and keep the WAF rule and D1 limits.
4. Deploy with `wrangler deploy`. Set the votes route to **fail closed** in the
   zone’s Worker route settings. Keep the download counter’s routes **fail open**.
   Keep request logging and tracing disabled for the votes route and Worker
   wherever configuration offers that choice.
5. After the first scheduled run, verify that the snapshot is served from R2 with
   the JSON content type. Check that a non-POST request to the votes route gets
   405 and that the ISO and stats routes still behave as before.

## Limits and storage

- The zone WAF handles bursts before they consume Worker invocations. The
  in-Worker rate-limit binding drops sustained bursts before D1 using an
  IP-derived HMAC key. Its counters are approximate and per Cloudflare location.
- D1 admits at most 30 accepted requests and three first-time voter IDs per IP
  per UTC day, and checks the 50-change cap per voter. A successful retry that
  repeats the same rating counts toward the request caps and leaves the vote and
  publication version unchanged. Vote removal does not free an identity slot.
- D1 admits at most 5,000 accepted requests per UTC day globally. Admission,
  aggregate updates, and vote changes share a single atomic statement. Rejected
  requests reaching D1 still require indexed lookups. Requests reaching the Worker
  still count toward Cloudflare’s account-wide limit, including rejected requests.
  A sufficiently distributed flood can therefore exhaust the shared request
  budget. With fail-open ISO routes the downloads can continue, although the
  counter can miss requests while the account is over quota.
- The Worker uses a domain-separated HMAC-SHA256 for voter IDs and for the daily
  IP key. It writes no raw IPs or voter IDs to D1. Cron retains the current and
  previous UTC day’s counters and deletes older rows. Long-lived HMAC voter
  identities prevent vote removals from reopening the new-identity allowance.
  A random ID represents an installation. Multiple IDs spread across enough IPs
  can still influence ratings within the configured caps.
- Catalogue refreshes use the community index, official theme and plugin
  indexes, and the lockscreen choice catalogue. Shipped themes and bundled
  plugins also have official keys. Failed catalogue fetches or validation leave
  the previous allowlist intact. Vote rows survive catalogue removal. Aggregate
  exports include currently listed items and omit averages below three votes.
  Cron reads summary rows without scanning the votes and retries a failed R2 write
  on the next run.

Cloudflare documents the [rate-limit binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)
and the [account limits and Worker route fail modes](https://developers.cloudflare.com/workers/platform/limits/).
