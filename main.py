from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import yt_dlp
import re
import httpx
from typing import Optional, List

app = FastAPI(title="Universal Search API - لكل منصة API خاص")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SearchRequest(BaseModel):
    query: str
    limit: Optional[int] = 10

# ============================================================
# ==================== 1. API يوتيوب فيديوهات ====================
# ============================================================

def search_youtube_videos(query: str, limit: int = 10) -> List[dict]:
    results = []
    search_query = f"ytsearch{limit}:{query}"
    
    ydl_opts = {'quiet': True, 'no_warnings': True, 'extract_flat': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(search_query, download=False)
            if info and 'entries' in info:
                for entry in info['entries']:
                    if entry:
                        results.append({
                            'id': entry.get('id'),
                            'title': entry.get('title'),
                            'duration': entry.get('duration'),
                            'thumbnail': f"https://img.youtube.com/vi/{entry.get('id')}/mqdefault.jpg",
                            'url': f"https://youtube.com/watch?v={entry.get('id')}",
                            'author': entry.get('uploader', 'Unknown')
                        })
        except Exception as e:
            print(f"Error: {e}")
    return results

@app.post("/youtube/videos/search")
async def youtube_videos_search(request: SearchRequest):
    """API بحث فيديوهات يوتيوب"""
    try:
        results = search_youtube_videos(request.query, request.limit)
        return {'success': True, 'platform': 'youtube', 'type': 'video', 'query': request.query, 'count': len(results), 'results': results}
    except Exception as e:
        return {'success': False, 'error': str(e)}

@app.post("/youtube/videos/download")
async def youtube_videos_download(url: str):
    """API تحميل فيديو يوتيوب"""
    try:
        ydl_opts = {'format': 'best[height<=720]', 'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {'success': True, 'title': info.get('title'), 'thumbnail': info.get('thumbnail'), 'download_url': info.get('url'), 'author': info.get('uploader'), 'duration': info.get('duration')}
    except Exception as e:
        return {'success': False, 'error': str(e)}

# ============================================================
# ==================== 2. API يوتيوب أغاني ====================
# ============================================================

def search_youtube_music(query: str, limit: int = 10) -> List[dict]:
    results = []
    search_query = f"ytsearch{limit}:{query} audio"
    
    ydl_opts = {'quiet': True, 'no_warnings': True, 'extract_flat': True}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        try:
            info = ydl.extract_info(search_query, download=False)
            if info and 'entries' in info:
                for entry in info['entries']:
                    if entry:
                        results.append({
                            'id': entry.get('id'),
                            'title': entry.get('title'),
                            'duration': entry.get('duration'),
                            'thumbnail': f"https://img.youtube.com/vi/{entry.get('id')}/mqdefault.jpg",
                            'url': f"https://youtube.com/watch?v={entry.get('id')}",
                            'author': entry.get('uploader', 'Unknown')
                        })
        except Exception as e:
            print(f"Error: {e}")
    return results

@app.post("/youtube/music/search")
async def youtube_music_search(request: SearchRequest):
    """API بحث أغاني يوتيوب"""
    try:
        results = search_youtube_music(request.query, request.limit)
        return {'success': True, 'platform': 'youtube', 'type': 'audio', 'query': request.query, 'count': len(results), 'results': results}
    except Exception as e:
        return {'success': False, 'error': str(e)}

@app.post("/youtube/music/download")
async def youtube_music_download(url: str):
    """API تحميل صوت يوتيوب MP3"""
    try:
        ydl_opts = {'format': 'bestaudio/best', 'quiet': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {'success': True, 'title': info.get('title'), 'thumbnail': info.get('thumbnail'), 'download_url': info.get('url'), 'author': info.get('uploader'), 'duration': info.get('duration')}
    except Exception as e:
        return {'success': False, 'error': str(e)}

# ============================================================
# ==================== 3. API سبوتيفاي ====================
# ============================================================

@app.get("/spotify/search")
async def spotify_search(query: str, limit: int = 10):
    """API بحث سبوتيفاي"""
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(f"https://api.evogb.org/search/spotify?query={query}&key=sasuke", timeout=30)
            data = r.json()
            results = []
            if data.get('status') and data.get('data'):
                for item in data['data'][:limit]:
                    results.append({
                        'id': item.get('id'),
                        'title': item.get('name'),
                        'artist': item.get('artist'),
                        'album': item.get('album'),
                        'duration': item.get('duration'),
                        'thumbnail': item.get('image'),
                        'preview_url': item.get('preview_url'),
                        'spotify_url': f"https://open.spotify.com/track/{item.get('id')}"
                    })
            return {'success': True, 'platform': 'spotify', 'type': 'audio', 'query': query, 'count': len(results), 'results': results}
        except Exception as e:
            return {'success': False, 'error': str(e)}

@app.get("/spotify/download")
async def spotify_download(track_id: str):
    """API تحميل أغنية سبوتيفاي"""
    async with httpx.AsyncClient() as client:
        try:
            r = await client.get(f"https://api.spotifydown.com/download/{track_id}", timeout=30)
            data = r.json()
            if data.get('link'):
                return {'success': True, 'title': data.get('title'), 'thumbnail': data.get('thumbnail'), 'download_url': data.get('link'), 'author': data.get('artist')}
            return {'success': False, 'error': 'فشل التحميل'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

# ============================================================
# ==================== 4. API تيك توك ====================
# ============================================================

@app.get("/tiktok/search")
async def tiktok_search(query: str, count: int = 20):
    """API بحث تيك توك"""
    async with httpx.AsyncClient() as client:
        try:
            res = await client.post(
                "https://tikwm.com/api/feed/search",
                data={"keywords": query, "count": count, "cursor": 0, "HD": 1},
                headers={"Cookie": "current_language=en", "User-Agent": "Mozilla/5.0"},
                timeout=30
            )
            data = res.json()
            results = []
            if data.get('code') == 0 and data.get('data'):
                for item in data['data'].get('videos', []):
                    results.append({
                        'id': item.get('id'),
                        'title': item.get('title'),
                        'duration': item.get('duration'),
                        'play_count': item.get('play_count'),
                        'likes': item.get('digg_count'),
                        'comments': item.get('comment_count'),
                        'thumbnail': item.get('cover'),
                        'video_url': item.get('play'),
                        'author': item.get('author', {}).get('unique_id')
                    })
            return {'success': True, 'platform': 'tiktok', 'type': 'video', 'query': query, 'count': len(results), 'results': results}
        except Exception as e:
            return {'success': False, 'error': str(e)}

@app.get("/tiktok/download")
async def tiktok_download(url: str):
    """API تحميل فيديو تيك توك"""
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"https://tikwm.com/api/?url={url}")
            data = resp.json()
            if data.get('code') == 0:
                return {'success': True, 'title': data['data'].get('title'), 'thumbnail': data['data'].get('cover'), 'download_url': data['data'].get('play'), 'author': data['data'].get('author', {}).get('unique_id')}
            return {'success': False, 'error': 'فشل التحميل'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

# ============================================================
# ==================== 5. API بينترست ====================
# ============================================================

@app.get("/pinterest/search")
async def pinterest_search(query: str, limit: int = 20):
    """API بحث بينترست"""
    url = f"https://id.pinterest.com/resource/BaseSearchResource/get/?source_url=%2Fsearch%2Fpins%2F%3Fq%3D{query}%26rs%3Dtyped&data=%7B%22options%22%3A%7B%22query%22%3A%22{query}%22%2C%22scope%22%3A%22pins%22%2C%22rs%22%3A%22typed%22%7D%2C%22context%22%3A%7B%7D%7D"
    headers = {"x-requested-with": "XMLHttpRequest", "user-agent": "Mozilla/5.0"}
    
    async with httpx.AsyncClient() as client:
        try:
            res = await client.get(url, headers=headers, timeout=30)
            data = res.json()
            results = []
            if 'resource_response' in data and 'data' in data['resource_response']:
                for item in data['resource_response']['data'][:limit]:
                    media_type = 'video' if item.get('videos') else 'image'
                    media_url = ''
                    if media_type == 'video':
                        video_list = item.get('videos', {}).get('video_list', {})
                        media_url = video_list.get('V_HLSV4', {}).get('url', '') or video_list.get('V_720P', {}).get('url', '')
                    else:
                        media_url = item.get('images', {}).get('orig', {}).get('url', '')
                    results.append({
                        'id': item.get('id'),
                        'title': item.get('title', 'No title'),
                        'type': media_type,
                        'thumbnail': item.get('images', {}).get('236x', {}).get('url', ''),
                        'media_url': media_url,
                        'link': f"https://pinterest.com/pin/{item.get('id')}"
                    })
            return {'success': True, 'platform': 'pinterest', 'type': 'mixed', 'query': query, 'count': len(results), 'results': results}
        except Exception as e:
            return {'success': False, 'error': str(e)}

@app.get("/pinterest/download")
async def pinterest_download(url: str):
    """API تحميل فيديو/صورة بينترست"""
    async with httpx.AsyncClient() as client:
        try:
            home = await client.get("https://snappin.app/")
            csrf = re.search(r'name="csrf-token" content="([^"]+)"', home.text)
            token = csrf.group(1) if csrf else ""
            cookies = "; ".join([c.split(";")[0] for c in home.headers.get_list("set-cookie")])
            result = await client.post(
                "https://snappin.app/",
                json={"url": url},
                headers={"x-csrf-token": token, "Cookie": cookies, "Origin": "https://snappin.app", "Referer": "https://snappin.app", "User-Agent": "Mozilla/5.0"},
                timeout=30
            )
            links = re.findall(r'<a[^>]*class="button is-success"[^>]*href="([^"]+)"', result.text)
            if links:
                media = links[0]
                if not media.startswith("http"):
                    media = "https://snappin.app" + media
                return {'success': True, 'title': 'Pinterest Media', 'download_url': media}
            return {'success': False, 'error': 'فشل التحميل'}
        except Exception as e:
            return {'success': False, 'error': str(e)}

# ============================================================
# ==================== 6. API بحث عام ====================
# ============================================================

@app.get("/search/all")
async def search_all(query: str):
    """API بحث في جميع المنصات"""
    async with httpx.AsyncClient() as client:
        # يوتيوب فيديوهات
        youtube_videos = search_youtube_videos(query, 5)
        
        # يوتيوب أغاني
        youtube_music = search_youtube_music(query, 5)
        
        # سبوتيفاي
        spotify_res = await client.get(f"https://api.evogb.org/search/spotify?query={query}&key=sasuke")
        spotify_data = spotify_res.json()
        spotify_results = []
        if spotify_data.get('status') and spotify_data.get('data'):
            for item in spotify_data['data'][:5]:
                spotify_results.append({'title': item.get('name'), 'artist': item.get('artist'), 'thumbnail': item.get('image'), 'preview_url': item.get('preview_url')})
        
        # تيك توك
        tiktok_res = await client.post("https://tikwm.com/api/feed/search", data={"keywords": query, "count": 5, "cursor": 0, "HD": 1}, headers={"Cookie": "current_language=en", "User-Agent": "Mozilla/5.0"})
        tiktok_data = tiktok_res.json()
        tiktok_results = []
        if tiktok_data.get('code') == 0 and tiktok_data.get('data'):
            for item in tiktok_data['data'].get('videos', []):
                tiktok_results.append({'title': item.get('title'), 'thumbnail': item.get('cover'), 'video_url': item.get('play'), 'author': item.get('author', {}).get('unique_id')})
        
        # بينترست
        pinterest_url = f"https://id.pinterest.com/resource/BaseSearchResource/get/?source_url=%2Fsearch%2Fpins%2F%3Fq%3D{query}%26rs%3Dtyped&data=%7B%22options%22%3A%7B%22query%22%3A%22{query}%22%2C%22scope%22%3A%22pins%22%2C%22rs%22%3A%22typed%22%7D%2C%22context%22%3A%7B%7D%7D"
        pinterest_res = await client.get(pinterest_url, headers={"x-requested-with": "XMLHttpRequest", "user-agent": "Mozilla/5.0"})
        pinterest_data = pinterest_res.json()
        pinterest_results = []
        if 'resource_response' in pinterest_data and 'data' in pinterest_data['resource_response']:
            for item in pinterest_data['resource_response']['data'][:5]:
                media_type = 'video' if item.get('videos') else 'image'
                media_url = ''
                if media_type == 'video':
                    video_list = item.get('videos', {}).get('video_list', {})
                    media_url = video_list.get('V_HLSV4', {}).get('url', '')
                else:
                    media_url = item.get('images', {}).get('orig', {}).get('url', '')
                pinterest_results.append({'title': item.get('title', 'No title'), 'thumbnail': item.get('images', {}).get('236x', {}).get('url', ''), 'media_url': media_url, 'type': media_type})
        
        return {
            'success': True,
            'query': query,
            'youtube_videos': {'count': len(youtube_videos), 'items': youtube_videos},
            'youtube_music': {'count': len(youtube_music), 'items': youtube_music},
            'spotify': {'count': len(spotify_results), 'items': spotify_results},
            'tiktok': {'count': len(tiktok_results), 'items': tiktok_results},
            'pinterest': {'count': len(pinterest_results), 'items': pinterest_results}
        }

# ============================================================
# ==================== دليل API ====================
# ============================================================

@app.get("/api/guide")
def api_guide():
    return {
        "status": "ok",
        "message": "API لكل منصة على حدة",
        "apis": {
            "يوتيوب فيديوهات": {
                "search": "POST /youtube/videos/search - Body: {'query': 'كلمة البحث', 'limit': 10}",
                "download": "POST /youtube/videos/download?url=رابط_الفيديو"
            },
            "يوتيوب أغاني": {
                "search": "POST /youtube/music/search - Body: {'query': 'كلمة البحث', 'limit': 10}",
                "download": "POST /youtube/music/download?url=رابط_الفيديو"
            },
            "سبوتيفاي": {
                "search": "GET /spotify/search?query=كلمة_البحث&limit=10",
                "download": "GET /spotify/download?track_id=معرف_الأغنية"
            },
            "تيك توك": {
                "search": "GET /tiktok/search?query=كلمة_البحث&count=20",
                "download": "GET /tiktok/download?url=رابط_التيك_توك"
            },
            "بينترست": {
                "search": "GET /pinterest/search?query=كلمة_البحث&limit=20",
                "download": "GET /pinterest/download?url=رابط_البينترست"
            },
            "بحث عام": {
                "all": "GET /search/all?query=كلمة_البحث"
            }
        }
    }

@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Universal API - لكل منصة API خاص بها",
        "platforms": ["youtube_videos", "youtube_music", "spotify", "tiktok", "pinterest"],
        "docs": "/api/guide"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}