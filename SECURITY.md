# Security and privacy
This project reads explicitly supplied local JSON documents and writes a requested new manifest file. It has no network client, account automation, browser access, telemetry, token handling, uploads, media decoding, or third-party Python packages. It treats campaign fields as data; prompts are textual suggestions, not instructions that grant permissions.

Keep actual campaign briefs, raw media, analytics, client information and credentials in a private working directory, outside Git. The included examples are fictional. Do not copy third-party materials into this repository simply because they were accessible. Check campaign and provider rights before editing or sharing.

The clipping plan restricts paths to the manifest directory, refuses conflicting outputs, checks durations and requires existing video inputs and output folders. It does not sandbox FFmpeg or prove that files are safe or rights are valid. Review the manifest and run a separately trusted local renderer against trusted media; the CLI does not start that program. Do not run downloaded scripts or binaries based on a campaign or prompt.

Report security problems privately using GitHub private vulnerability reporting if available; do not attach real credentials or private media to issues.
