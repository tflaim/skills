# CI: where the time goes

Get timings with `gh run list --json` and `gh run view <id> --json jobs`. Wall time is what people wait for; runner minutes are what gets billed. Parallel jobs cut the first and can raise the second, so report both.

Only work on the critical path cuts wall time. Recompute the path after each win, because it moves.

1. **Skip**: path filters, affected-only builds, cancelling superseded runs, drafts. A required check that is skipped can block a merge or wave one through, so test both.
2. **Unblock**: `needs:` edges that no artifact or order requires.
3. **Split**: shard tests by recorded time; a matrix for platforms and packages. Setup repeats in every shard, so check it doesn't eat the gain.
4. **Cache**: dependencies, compiler and build output, Docker layers, browsers. Check the hit rate and restore time. A cache that restores slower than it rebuilds is a loss.
5. **Do less**: shallow clone, install only what the job needs, one build shared as an artifact, no duplicate push and pull-request runs.
6. **Runner**: first see whether the job is short of CPU, memory, disk or network. Then compare a larger GitHub runner, an arm64 one, and faster hosts such as Blacksmith and Depot on this repo's own job.

Runner prices and included minutes change and comparison sites disagree. Read each vendor's own pricing page on the day and cite it with the date.

A new runner host can see the code and the job's secrets. Installing its GitHub App, signing up or adding billing is the user's step. Bring them the comparison and the expected saving, and rate it high risk.

For parallel multi-platform releases, fan out per-target builds in a matrix that uploads artifacts and run a single downstream publish job once every target succeeds.
