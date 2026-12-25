# App: what costs money or makes users wait

Rank by calls per day × cost per call. Count queries and bytes from logs, traces or a local run against realistic data; reading the code only suggests where to look.

1. **Repeated database trips**: a query inside a loop, the same row read twice in a request, sequential awaits that don't depend on each other. Batch, join, or load once per request.
2. **Over-fetching**: `select *`, whole relations for a count, no limit, columns nobody reads.
3. **Missing indexes**: check the query plan on production-sized data. Building an index can lock writes.
4. **Missing caches**: name the key, the lifetime and what clears it. The key must include everything the answer depends on: user, tenant, role, locale, flags. Prices, permissions and balances need a stated tolerance for being stale.
5. **Payloads**: unused fields, uncompressed responses, oversized images, bundles that ship server code.
6. **Logs and traces**: per-row or per-request debug lines, duplicate events, high-cardinality labels. Check alerts, dashboards and audit rules before cutting one.
7. **Jobs**: schedules that find nothing to do, polling where an event exists, retries that never succeed, previews and environments left on. Ask who reads the output before removing one.
8. **Providers**: idle or oversized instances, egress between regions, model calls with a bigger model or prompt than the task needs.

Fewer trips that change what the user sees are a behavior change, not a win. Compare outputs before and after.
