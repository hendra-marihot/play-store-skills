# Social content hand-off

Output: `social-content/<app>-launch/`, one file per platform plus `summary.md`. If a `generate-social-content` command or skill is installed (Claude Code: `/generate-social-content`; other agents: a workflow of the same name), hand it the brief below so its platform writers never guess, then run the checks under *After generation*. If none is installed, write the files yourself to the structure below.

## Brief fields

- Product one-liner + positioning sentence.
- Platform, price model, ads/IAP, store.
- Feature list, five to eight bullets, with the one or two numbers that make the product concrete.
- Voice file (`$VOICE_FILE`, default `~/.claude/voice.md`; drop this field when there is none) and which mode: product (launch) vs personal (weekend project).
- Facts sources: spec file, listing copy, the code file for any headline formula.
- Assets with exact paths and dimensions: cards (carousel-ready), promo video (length, portrait, bgm, no voiceover, beat list with timings), feature graphic.
- Store link placeholder `[PLAY LINK]`.
- Timezone for post timing.
- Honest limitations to disclose (Reddit will find them).

## Platforms and file structure

Eight files, `<platform>.md` each:

| File | Platform | Shape |
|---|---|---|
| `twitter.md` | X / Twitter | Launch thread of 5-7 posts, promo video on the first; two standalone posts for later in the week |
| `linkedin.md` | LinkedIn | One builder's-note post, 150-250 words, feature graphic or first card, no hashtag wall |
| `instagram.md` | Instagram | Carousel caption for cards 1-8 plus a Reel caption for the promo; hashtags in a separate block |
| `tiktok.md` | TikTok | Reel caption plus the on-screen text per beat, matching the promo timings |
| `threads.md` | Threads | Short launch post and two follow-ups |
| `reddit.md` | Reddit | One "I built X" post per subreddit (two or three), limitations stated up front, no store badges in the body |
| `whatsapp.md` | WhatsApp | Status caption for the promo (under 30 s so it is not split) plus a one-paragraph group message |
| `producthunt.md` | Product Hunt | Tagline, description, first maker comment; check the form's current limits when pasting |

Each file carries, in this order: a one-line *when to post* header (day and local time), the copy, the exact asset path it uses, and `[PLAY LINK]` where the store URL goes. Every claim traces to the listing copy or the code; the posts assert nothing new, and every pill or headline is scoped the way `listing-template.md` requires. Finish with a humanizer pass (drop hype adjectives, use contractions, one concrete number per post).

## After generation

- Grep the set for the personal-anecdote number that recurs across posts (a streak, a score, a total) and make it the same everywhere.
- Cross-check any cadence or limit claim the posts make against the code; stale spec lines surface here.
- Write `summary.md`: overview table, Week 0 (listing video to YouTube first so `[PLAY LINK]` and the video link resolve), Week 1 launch, Week 2 follow-ups, cross-platform tips.
