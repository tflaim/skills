# Runtime checks

## Bundled script

```sh
node <skill-dir>/scripts/runtime-audit.mjs <url> --out <dir outside the repo>
```

Needs Playwright, resolved from the current directory, then the skill, then `~/node_modules`. If the script can't find it, ask before installing, or do these checks by hand with the session's browser tool.

The default run only loads, hovers and tabs. These options **click for real**, so use them on local or seeded data. Repeat an option for more selectors.

| Option | Tests |
| --- | --- |
| `--row <css>` | B6: clicks the row's body, away from links, and expects something to happen |
| `--state <css>` | B7: clicks a tab or filter, reloads, and expects the same selection |
| `--click <css>` | B3, B1: records what moves after the click and how many dialogs are open |
| `--storage-state <file>` | Signed-in screens, from a Playwright storage state |
| `--compare <dir>` | Links, controls, fields and headings missing since an earlier run |
| `--only <names>` | Just these checks, comma-separated, as named in the output |

It writes `report.json`, `wiring.json` and screenshots. It covers cold load under Slow 4G at 390 and 1440 px with loading frames, overflow from 320 to 1440 px (640 stands in for 200% zoom on a 1280 screen), hover shift, covered controls, tab order with focus visibility, uncaught errors, and axe if the project has `axe-core`.

**Look at the images.** `load-*` frames show chained loaders (B4) and an empty state before data arrives (B5). `width-*` shows crowding that overflow numbers miss.

What it can't see: scrollbars (headless Chrome hides them), movement done with transforms, shifts below the fold, cross-origin iframes, and changes beyond the first 40 controls or 60 tab stops. A pass says nothing about those.

## By hand

Drive these with a browser tool:

- **Main flow** to the end, including one invalid submit. Watch what moves and where focus lands.
- **Data**: empty, one, worst-case and many. Change it at the data boundary (fixture, mock or stubbed response).
- **Failed request**: block the API call. The screen must say it failed (B5).
- **Interruption**: reopen a panel while it closes, press Escape halfway, switch tabs quickly (B15).
- **Scrollbar**: macOS and headless Chrome hide this shift. Launch with `ignoreDefaultArgs: ['--hide-scrollbars']` and `args: ['--disable-features=OverlayScrollbar']`, then do whatever takes the page from fitting one screen to scrolling, or back: switch tabs, open a panel, load more rows. Open a dialog too if there is one. The content's `getBoundingClientRect()` must keep its x and width (B3).
- **Dark mode** and **RTL**, if the product supports them.
- **Fake function**: watch the network while submitting (B14).

## Static detector

If the workspace already has a static UI linter or design-tell detector installed, run it against the URL or changed component files for extra leads on visual tells. Pattern-only scans miss runtime issues, so silence there does not replace running the page.
