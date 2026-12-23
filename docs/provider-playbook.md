# Video generation provider playbook

This is an independent planning tool. It produces prompts and shot plans, not AI video files directly. The user runs the prompts through a licensed provider, then imports the resulting local files for editing and visual review. Account quotas, models, audio, watermark/provenance, cost and commercial-use permissions change; check them in the provider and campaign brief each time.

## Plan before spending credits

1. Confirm the campaign accepts AI-generated footage, sound and the specific concept. If the campaign is clipping-only, use its authorised footage instead.
2. Select a reference that is relevant to the product/audience. Document only observable signals (e.g. published views, likes, visible structure); do not infer conversion or payout from engagement. Analyse the opening second, framing, cuts, sound, CTA and why the mechanic might work. Build an original concept; do not copy someone else's assets, likeness or testimony.
3. Produce a shot plan: frame, subject, camera movement, lighting, duration, sound, negative constraints. Prefer a single clear idea per clip, natural lighting and stable objects. Use real authorized screen captures for product proof; generated footage illustrates rather than proves actual use.
4. Choose a provider and verify its available credit balance, resolution, aspect ratio, exact proposed cost and policy before submitting the prompt. Never buy additional credits or create accounts to evade limits automatically.
5. Export the original file, preserve provenance and render an editable working copy. Review the first frames and every transition, check subtitles, pronunciation, audio, distortion, logos, duration and the destination's disclosure requirements.

## Google Gemini Apps

Use the video creation feature in the [Gemini app](https://gemini.google.com/). [Official video generation help](https://support.google.com/gemini/answer/16126339) describes supported workflows; [official limits guidance](https://support.google.com/gemini/answer/16275805) explains changing feature and usage limits. Choose the supported portrait format when available. Paste the shot prompt, verify selected model and quota, generate only the intended concept, then download the original output. Access depends on the plan and region; the web workflow is not an API and does not establish a guaranteed free quota.

## Google Flow

Use [Google Flow](https://flow.google.com/) for planned shots/stories. Pick the appropriate model and 9:16 aspect ratio when available; verify the UI's exact credit charge for every requested output. Use the existing quota only when the campaign fits, and save the original downloaded file before editing. A Flow subscription or credits are not automatically transferable to an API plan.

## Muse

Use the [Muse website](https://muse.ai/) if its currently available generator and permissions fit the brief. Verify the capability, quota, output terms and commercial-use rights in the account. No Muse API, integration, or free quota is claimed by this project. 

## Other generators and editors

The prompt planning format is provider-neutral. You may use a locally installed tool or a documented service API that you are authorized to use. Treat API credentials as secrets; never add them to a public manifest, prompt example, or Git repository. This project does not automate logins, bypass CAPTCHAs, purchase, or upload on your behalf.

For deterministic trim and vertical export after footage generation, use the separate [Local Video Clipper](https://github.com/Altura-ma/local-video-clipper), or your existing editor. The first release intentionally does not auto-transcribe or automatically find highlights.

## Example prompt (fictional brand)

> A single original 8-second vertical smartphone video of two plain sweaters on an ordinary bed, with a matching pair of trousers. Natural morning light and subtle handheld movement only, no hands, people, brand logos, text, invented interface, floating objects or magical transformation. Ambient sound, no commercial music. This is illustrative B-roll, not a demonstration of an actual app. Export in a supported portrait format. Verify cost and rights before generation.

Add a clear caption and any sponsorship / AI label required by the platform and campaign during editing. Do not frame generic AI footage as a real testimonial or deceptive product result.
