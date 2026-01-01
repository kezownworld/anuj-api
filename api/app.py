from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse, FileResponse
import yt_dlp
import httpx
import os
import tempfile
from typing import Optional

app = FastAPI()


@app.get("/api/download")
async def download(
    url: str = Query(..., description="Instagram reel URL to extract"),
    stream: Optional[bool] = Query(False, description="If true, stream the media bytes through this API"),
):
    """Return a direct download URL and basic metadata for an Instagram reel.

    If `stream=true` the endpoint will download and merge audio+video, then stream it.
    """
    try:
        # For metadata-only, use faster extraction
        if not stream:
            ydl_opts = {"quiet": True, "no_warnings": True}
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
            
            download_url = info.get("url")
            
            # If no direct URL, pick best available format
            if not download_url:
                formats = info.get("formats") or []
                best = None
                
                # First, try format with both audio AND video
                for f in formats:
                    has_video = f.get("vcodec") and f.get("vcodec") != "none"
                    has_audio = f.get("acodec") and f.get("acodec") != "none"
                    is_http = f.get("protocol") in ("https", "http")
                    
                    if has_video and has_audio and is_http:
                        if not best or (f.get("tbr") or 0) > (best.get("tbr") or 0):
                            best = f
                
                if best:
                    download_url = best.get("url")
            
            result = {
                "title": info.get("title"),
                "uploader": info.get("uploader") or info.get("uploader_id"),
                "upload_date": info.get("upload_date"),
                "id": info.get("id"),
                "download_url": download_url,
            }
            return JSONResponse(result)
        
        # For streaming, download the best available format
        temp_dir = tempfile.gettempdir()
        reel_id = url.split("/")[-2] if "/" in url else "reel"
        output_template = os.path.join(temp_dir, f"reel_{reel_id}")
        
        ydl_opts = {
            "quiet": False,
            "no_warnings": True,
            "format": "best",  # Best format available
            "outtmpl": output_template,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            ext = info.get("ext", "mp4")
        
        # Determine output file path - check with and without extension
        output_path = f"{output_template}.{ext}"
        if not os.path.exists(output_path):
            output_path = output_template  # File may not have extension
        
        # Stream the file
        if os.path.exists(output_path):
            return FileResponse(
                output_path,
                media_type="video/mp4",
                filename="reel.mp4",
            )
        else:
            raise Exception(f"Downloaded file not found. Looked for: {output_path} or {output_template}.{ext}")

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
