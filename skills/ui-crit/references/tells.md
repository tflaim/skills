# Tells

Pattern → fix → keep. Ids are stable: a removed rule leaves a gap, a new one takes the next number.

**Real-state test**, used by several rules: an element bound to a condition or value carries state. An element that always renders the same is decoration.

## Looks

| Id | Pattern | Fix | Keep |
| --- | --- | --- | --- |
| L1 | Colored left stripe on a card or rounded element | Remove it | Row borders; a stripe that passes the real-state test |
| L2 | A badge on every row (Delivered, On time, Delayed) | Badge only the exception (Delayed); plain text or nothing for the rest | A status column people scan or filter by |
| L3 | Status dots, pulses and pills that fail the real-state test | Delete | Live state |
| L4 | Nested cards, borders inside borders | One container; separate with space | A nested object the user selects or moves as a unit |
| L5 | An icon in a tinted tile beside every heading or stat | Delete the icon | Icons that tell items apart at a glance |
| L6 | Tracked all-caps eyebrows, 01/02/03 numbering, middle-dot meta strings, "→" on links, small mono labels | Delete | Numbering for a real sequence; mono for code and ids |
| L7 | Old default: purple or blue gradients, gradient text, glows, sparkles | Product color, flat | Documented brand |
| L8 | New default: cream page with serif display and terracotta or orange accent; near-black with one acid accent; broadsheet hairlines and zero radius | Choose from the product (see direction.md) | Documented brand |
| L9 | SaaS card kit: identical white rounded cards, gray border, same soft shadow, one blue accent | Vary form by content: table, list, plain section | Truly equal, comparable items |
| L10 | Off-scale spacing, near-miss alignment, heading closer to what precedes it than what it heads | Existing scale; shared edges; group by proximity | |
| L11 | KPI row of stats nobody acts on | Delete, or show the one that changes a decision | Numbers the top task needs |
| L12 | Scattered entrance animations, decorative motion | Delete; at most one deliberate moment | Motion that explains a change. Use `review-animations` for depth |
| L13 | Hierarchy by weight: 700–900 headings, many sizes, body text under 12px, one figure as $48,210 and the next as $124,860.40 | A few sizes and two or three weights from the existing scale; one number format, tabular figures in columns | A documented type system |
| L14 | Emoji as icons or label decoration; icons of mixed sets, sizes or strokes | The project's icon set at one size and stroke, or no icon | Emoji users wrote or picked |
| L15 | Charts as decoration: a different color per bar in one series, glowing bars, a sparkline in every stat card, several equal charts | One lead chart; neutral marks with the accent on the one that matters | Colors that separate real series, with a legend or labels |
| L16 | Different controls for the same job on one screen or its sibling pages: a switch, a checkbox, a Yes/No dropdown and an On/Off pair that all turn a setting on | The project's existing control for that job, everywhere it appears | A different job: a switch that applies at once, a checkbox saved with its form |
| L17 | Several filled primary buttons competing in one view | Fill the one the top task needs; quieter styles for the rest | Truly equal choices; one repeated per item in a list |

## Behavior

| Id | Pattern | Fix | Keep |
| --- | --- | --- | --- |
| B1 | A dialog that opens another dialog | Inline picker, a step in the same dialog, or a page | A native file or permission prompt |
| B2 | Content moves on load: images, fonts, late data, banners | Reserve the space: dimensions, matched font metrics, same-size placeholder. Hiding or delaying content only masks it | Movement the user just asked for |
| B3 | Content moves on interaction: bold on hover or selection, border width change, "Copy → Copied!", an error pushing submit away, scrollbar vanishing behind a dialog, content jumping sideways when a classic scrollbar appears, counters jittering | Equal size in every state; reserve the message line; `scrollbar-gutter: stable`, with the scrollbar left visible; tabular figures | An accordion or expansion the user opened |
| B4 | Several loaders in a row, or placeholders shaped unlike the result | One skeleton shaped like the final layout | A separate loader for a truly independent slow region |
| B5 | Empty state shown while loading, or for a failed load | Separate loading, empty and error; error offers retry | |
| B6 | Row whose only target is a small "View" link; dead gaps between rows | Whole row is the target, ending in a chevron. Build it from a real link and keep other row actions separately reachable | Rows with nothing to open; rows whose text people select |
| B7 | Tab, filter, sort or page lost on refresh, back or share | Keep view state in the URL | Drafts, private or momentary state |
| B8 | Confirm dialog for a reversible action; irreversible action with neither | Undo for reversible; confirm naming the consequence for irreversible | |
| B9 | Missing states: hover, focus, active, disabled, loading, error, success | Add the ones that control can reach | |
| B10 | No visible focus, focus hidden under a sticky header, `div` click handlers, illogical tab order | Native elements, `:focus-visible`, `scroll-margin` | |
| B11 | Form fights the user: paste blocked, submit disabled without a reason, errors only in a toast, typing lost on leave | Submit stays enabled until the request starts; inline errors; focus the first; warn on unsaved changes | |
| B12 | Real data breaks it: long names, zero, one, thousands, missing fields | Truncate, wrap or clamp per field, with a way to read the full value; amounts and dates always show in full; `min-width: 0` on flex text. Use `break-ui` for depth | |
| B13 | Phone breakage: horizontal scroll, inputs under 16px zooming, hover-only controls, small targets, content dropped on mobile | Fix per cause. Use `mobile-native` for depth | |
| B14 | Fake function: a form that reports success with no request, dead links, controls that do nothing | Wire it, or Ask first | Labeled prototypes |
| B15 | Animation that restarts or blocks when interrupted | Transitions or springs that continue from the current position; honor reduced motion | |
| B16 | Conventional parts in unusual places, such as the total far from "Place order" | Look at how three real apps lay out this screen; put the decision beside its action | A difference that serves this product's task |
| B17 | Text under 4.5:1 (3:1 when large), or a control, focus ring or chart mark whose only visible cue is under 3:1. Muted gray on tint is the usual culprit | Darken the text or lighten the surface, using existing tokens; measure the rendered pair in every theme | Disabled controls; pure decoration |
| B18 | Status shown by color alone, or every status in the same color | Pair the color with a word or icon | |

## Words

Interface text only.

**Voice test**, applied before W1–W6 and L6 change any line. A line has voice when someone wrote it for this product: a joke, an aside, a mood, a character speaking, a nod to the subject ("Nobody here yet. Suspicious."). Stock is what any product could ship ("Let's go!", "Welcome back", "You're all set!").

- Preserve distinctive language unless it is False or obscures what the product does or how to use it. When it does, make the smallest clear rewrite that preserves its tone. Do not add an explanation that repeats what the screen already makes clear.
- Judge the line in context: can a first-time user understand the product and the next action from the screen? If yes, keep the voice. If unsure, keep it and list the uncertainty under Ask first.
- Before deleting a hint or heading, name what a first-time user loses. If the screen says it nowhere else, or the heading separates two groups, keep it.

Examples of the voice test:

- A guestbook says "Nobody here yet. Suspicious." beside "Sign the guestbook". Keep both; the action is clear, so add no explanation.
- A virtual gardening app’s only button says "Let’s grow!". Change it to "Plant your first seed". Keep the gardening voice while making the action clear.

| Id | Pattern | Fix | Keep |
| --- | --- | --- | --- |
| W1 | Subtitle that restates the title; helper text under every field; text that narrates a button ("Clicking this will…") | Delete | Formats, limits, consequences and costs the user can't guess |
| W2 | Labels that don't name the thing or the action: slogans ("Your files, finally free", "Let's go!") and stock buttons ("Submit", "OK", "Confirm") | Plain noun for a heading ("Files"), verb + object for a button ("Upload files") | Voice that passes the voice test; "OK" on a notice with nothing to decide |
| W3 | One action with several names across a flow | One name from button to confirmation | A name that tells a button apart from the heading above it |
| W4 | Welcome lines, and data repeated or irrelevant in every row ("Booked 3 days ago on the website") | Delete | Data the top task compares; a welcome that passes the voice test |
| W5 | Errors that apologize or stay vague | What happened and what to do next | |
| W6 | Empty state with a cute line and nothing to do | Apply the voice test; make what belongs here and the next action clear once | Voice when the surrounding screen already supplies both |
| W7 | Invented metrics, testimonials, uptime, "trusted by" | Remove from the screen and list it under Ask first | Claims with a source |
| W8 | Leaked design notes, internal jargon, implementation terms | The user's word for it, or delete | Terms expert users use |

L13–L15 draw on [unslop by Damir Sokolovsky](https://github.com/heydamir/unslop) (CC BY 4.0), reworded and condensed; B17–B18 on [Astryx](https://github.com/meta/astryx) design docs (MIT).
