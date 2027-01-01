# Kubernetes Motion YouTube 2027
Channel selection requires YOUTUBE_CHANNEL_ID in the private worker environment.
Calendar: 365 Shorts daily at 17:00 UTC, 52 Sunday tutorials at 09:00 UTC. 260 original animations, 105 paired case studies. No paid services. Existing LinkedIn process unchanged.
Shorts: automatic Buffer queue, max 10 posts, 24-hour spacing.
Tutorials: direct YouTube Data API, requires one-time local OAuth. Google Cloud console: create a free project with no billing, enable YouTube Data API v3, configure consent, set In production (Testing tokens expire), create Desktop OAuth client, save downloaded file as youtube/secrets/client_secret.json, run Connect-YouTube-Tutorials.cmd, open URL printed in terminal and approve dali channel. Never paste secrets into chat. API restrictions may require action by Google. No automatic upload until channel verified. 
Local state: youtube/state/calendar.json, publish-status.json, youtube.sqlite3, media/*.json and MP4s.
Services: mag-kubernetes-youtube-render, mag-kubernetes-youtube-publish. Docker Desktop must be running; restart unless stopped. Source evidence and media digest required before publish. Uncertain creations are not blindly retried.
Emergency pause: docker stop mag-kubernetes-youtube-publish; already scheduled posts must be paused in Buffer or YouTube Studio separately.
