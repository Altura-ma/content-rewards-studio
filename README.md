# Content Rewards Studio

[![Tests](https://github.com/Altura-ma/content-rewards-studio/actions/workflows/test.yml/badge.svg)](https://github.com/Altura-ma/content-rewards-studio/actions/workflows/test.yml)

**Independent project. Not affiliated with Content Rewards or any creator platform.**

A local, open-source Python toolkit for Content Rewards, clipping campaigns and other creator reward programs. Turn verified campaign rules into compliant AI-video prompts, editing manifests and a transparent earnings model. No paid API or Python package dependencies.

**What it does today:** validates campaign/candidate JSON; creates shot-by-shot video prompts and scripts for Muse, Google Flow, Gemini or generic generators; prepares authorized local video clips for FFmpeg through [Local Video Clipper](https://github.com/Altura-ma/local-video-clipper); checks declared caption and disclosure requirements; models reward income and calculates realized ROI.

**What it does not do:** discover campaigns, scrape accounts, download videos, generate media, sign into providers, buy credits, upload/post, submit entries or guarantee acceptance or payouts. Current rules, rights, provider costs, actual media and platform labels must be checked manually. No manipulation of views or requested rights/budget bypass.

Start with the [campaign research guide](docs/campaign-research.md) and [video provider playbook](docs/provider-playbook.md).

## Quick start

Python 3.10+; clone the repository. No Python dependencies to install.

```sh
git clone https://github.com/Altura-ma/content-rewards-studio.git
cd content-rewards-studio
```

Examples below are fictional; the year 2090 is intentional, so use the fixed clock:

```sh
python3 studio.py --as-of 2090-01-10T00:00:00Z validate examples/generation-campaign.json
python3 studio.py --as-of 2090-01-10T00:00:00Z prompt examples/generation-campaign.json examples/idea.json
python3 studio.py --as-of 2090-01-10T00:00:00Z check-post examples/generation-campaign.json examples/post.json
python3 studio.py roi examples/generation-campaign.json examples/performance.json
python3 -m unittest discover -s tests -v
```

For real use, leave out `--as-of`, copy and update the campaign file using current official terms. Never commit your private briefs, account data, media or credentials.

## Campaign fields

Use `examples/generation-campaign.json` as a template. Required fields:

- name, rules_reference, language, currency, platforms; source_rights (owned, licensed, campaign_authorized)
- allow_generated_video, allow_generated_audio, allow_clipping; require_commercial_disclosure, require_ai_disclosure (booleans)
- required_hashtags, required_mentions, audience_countries (lists); min_audience_share (0–1)
- min_duration, max_duration (seconds); active_from, active_until, submission_deadline (timezone-aware ISO timestamps)
- rate_per_1000, fee_fraction (0–1), minimum_eligible_views, minimum_payout, maximum_payout (number or null)
  
Optional fields: `first_required_hashtag` (must appear in required_hashtags), `submission_window_minutes` (relative to publication), `min_account_followers`, and `min_account_age_days`. If account minima are positive, candidates must include declared `account_followers` and `account_age_days` where required.

Only the creator can attest source rights; eligibility validation checks supplied information, not external facts. The audience share is optional in production plans because it may not yet be measured. A campaign that requires another constraint (e.g. first-frame text, mandatory assets, other hashtag/caption rules or account-specific restrictions) must be manually verified; this schema is not exhaustive.

## Generation

Fill in `examples/idea.json`: platform, language, rights, AI audio/video flags, target duration, provider, authorized credit cap, max_new_spend (currently zero), original hook, message and timed shots. Each shot needs visual, camera, narration and seconds; durations must match the candidate target. Provider selection changes guidance (not API calls). This output is a production brief, not actual media. Confirm current credits/model limitations in the provider and inspect the generated result. Use original assets and legally licensed audio.

## Clipping

Prepare rights-attested local source files in a working directory; this does not download them. For the fictional example, supply your own authorized MP4 named `authorized-source.mp4` (at least 17 seconds), create the `out/` directory and adapt the timestamp and campaign fields. Then:

```sh
python3 studio.py --as-of 2090-01-10T00:00:00Z plan-clips examples/clipping-campaign.json examples/clips.json manifest.json
# Run your separately reviewed copy of Local Video Clipper:
python3 /path/to/local-video-clipper/clipper.py batch manifest.json --dry-run
# After reviewing the planned FFmpeg operations:
python3 /path/to/local-video-clipper/clipper.py batch manifest.json
```

The manifest uses paths relative to its directory. No absolute or parent traversal paths; output must be new, sources present and output directories already created. No clipping/downloading/installing happens in Studio itself. Local Video Clipper validates inputs and performs the rendering. A source may be shorter than the requested end time; inspect actual duration, frames and audio before publishing.

## Caption QA

Use `check-post` with the declared campaign language, clip duration, source rights, hashtags, mentions, and commercial and AI disclosure flags. Optional `post_time` and `submitted_at` are checked against the campaign timestamps and any configured relative submission window. Missing timing data is not verified. The optional first required hashtag is checked in caption order. This checks declarations only; verify the UI flags, actual export, claims, account eligibility and disclosures before posting.

## Reward tracking

Copy the [empty creator ledger template](templates/creator-ledger.csv) into a private work directory to track the status of each clip. Keep personal account analytics and payout records outside Git.

`roi` takes raw_views, optional eligible_views, cost, hours, status (draft/submitted/rejected/accepted/paid), optional approved_net_amount and paid_net_amount. Mixed currencies are unsupported: enter cost in the campaign currency. Modeled gross reward = rate × eligible views / 1000, reduced to zero below minimum view or gross payout thresholds, capped, then reduced by the configured fee. Some platforms apply different terms; adjust the model inputs or calculate manually. Missing eligible views yields an unknown estimate. Confirmed payments drive realized profit and ROI, never raw views or modeled revenue. No guarantees.

## Agent workflow

[SKILL.md](SKILL.md) contains a portable workflow for AI coding assistants: inspect terms, analyze legal creative references, produce original shot plans, verify quality/disclosures, obtain review, measure results. No credentials or private artifacts are included.

## Français

Boîte à outils locale pour préparer des vidéos IA et du clipping autorisé pour des campagnes rémunérées. Commence par vérifier les règles réelles, puis utilise les exemples JSON. L'outil ne publie rien, ne dépense aucun crédit et ne promet aucun revenu. Les sous-titres, droits, mentions et labels restent à vérifier dans la vidéo finale; seules les sommes effectivement versées comptent comme revenu réalisé.

## License

MIT for original code and synthetic examples. Third-party tools and campaign materials retain their own licenses and terms.
