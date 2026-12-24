# NeWaVe

NeWaVe can publish generated videos to the YouTube channel
`@DreamScapeStudioDS2` through YouTube Data API OAuth.

## Setup

1. Create a Google Cloud OAuth 2.0 **Desktop app** client.
2. Enable the **YouTube Data API v3** for the project.
3. Download the client JSON and save it outside the repository.
4. Install and authorize NeWaVe:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e .
export GOOGLE_OAUTH_CLIENT_JSON=/absolute/path/to/client.json
.venv/bin/python -m newave_youtube authorize
```

The authorization grants upload access only to the Google account that owns
the `@DreamScapeStudioDS2` channel.

## Publish a video

```bash
.venv/bin/python -m newave_youtube upload \
  --video /absolute/path/to/video.mp4 \
  --title "NeWaVe video" \
  --description "Created by NeWaVe" \
  --privacy private
```

Use `--privacy public` only for intentional public releases.