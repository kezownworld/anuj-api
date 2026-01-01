# Instagram Reel Download API

Simple FastAPI endpoint that extracts a direct download URL (and basic metadata) for an Instagram reel using `yt-dlp`.

## Deployment (Vercel)

- Ensure `requirements.txt` is present.
- Place `api_download.py` in your project root or `api/` folder (depending on your Vercel setup).
- Vercel Python builder expects an ASGI app; this file exposes `app` which FastAPI provides.

## Usage

GET /api/download?url=<INSTAGRAM_REEL_URL>

### Optional Query Parameters

- `stream=true` - Proxy the media bytes through the API (returns the file bytes instead of just the URL).

## Examples

Get metadata and direct URL:

```bash
curl "https://your-deployment.vercel.app/api/download?url=https://www.instagram.com/reel/XXXXXXXXX/"
```

Stream bytes through the API (download via API):

```bash
curl -L "https://your-deployment.vercel.app/api/download?url=https://www.instagram.com/reel/XXXXXXXXX/&stream=true" -o reel.mp4
```

## Response (JSON when not streaming)

```json
{
  "title": "...",
  "uploader": "...",
  "upload_date": "...",
  "id": "...",
  "download_url": "https://..."
}
```

## Notes

- This returns a direct media URL — the endpoint does not host the binary content itself (unless `stream=true`).
- Respect copyright and terms of service when downloading third-party content.
