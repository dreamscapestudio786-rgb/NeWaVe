import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
DEFAULT_TOKEN_PATH = Path.home() / ".config" / "newave" / "youtube-token.json"


def _client_json_path() -> Path:
    value = os.environ.get("GOOGLE_OAUTH_CLIENT_JSON")
    if not value:
        raise RuntimeError(
            "Set GOOGLE_OAUTH_CLIENT_JSON to the absolute path of your OAuth client JSON."
        )
    path = Path(value).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"OAuth client JSON not found: {path}")
    return path


def _credentials() -> Credentials:
    token_path = Path(
        os.environ.get("YOUTUBE_TOKEN_JSON", str(DEFAULT_TOKEN_PATH))
    ).expanduser()

    credentials = None
    if token_path.is_file():
        credentials = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if credentials and credentials.valid:
        return credentials
    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(credentials.to_json(), encoding="utf-8")
        return credentials

    flow = InstalledAppFlow.from_client_secrets_file(
        str(_client_json_path()), SCOPES
    )
    credentials = flow.run_local_server(port=0)
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.write_text(credentials.to_json(), encoding="utf-8")
    return credentials


def authorize(channel_handle: str) -> str:
    credentials = _credentials()
    youtube = build("youtube", "v3", credentials=credentials)
    channel = youtube.channels().list(part="snippet", mine=True).execute()
    items = channel.get("items", [])
    if not items:
        raise RuntimeError("The authorized account does not own a YouTube channel.")

    snippet = items[0]["snippet"]
    custom_url = snippet.get("customUrl", "")
    if channel_handle and custom_url.lower() not in (
        channel_handle.lower(),
        channel_handle.removeprefix("@").lower(),
    ):
        raise RuntimeError(
            f"Authorized channel is '{custom_url or snippet['title']}', "
            f"not '{channel_handle}'."
        )
    return snippet["title"]


def upload_video(
    *,
    video_path: str,
    title: str,
    description: str,
    privacy: str,
    tags: list[str] | None,
    category_id: str,
    channel_handle: str,
) -> dict:
    path = Path(video_path).expanduser()
    if not path.is_file():
        raise FileNotFoundError(f"Video not found: {path}")

    authorize(channel_handle)
    credentials = _credentials()
    youtube = build("youtube", "v3", credentials=credentials)
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "categoryId": category_id,
        },
        "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
    }
    if tags:
        body["snippet"]["tags"] = tags

    media = MediaFileUpload(str(path), resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body=body,
        media_body=media,
    )
    response = None
    while response is None:
        _status, response = request.next_chunk()
    return response
