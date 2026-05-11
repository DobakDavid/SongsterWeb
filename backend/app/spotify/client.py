import random
from typing import Any

import httpx

from app.core.config import settings
from app.spotify.models import SpotifyPlaylist, SpotifyTrack, SpotifyUserProfile


class SpotifyAPIError(Exception):
    def __init__(self, status_code: int, message: str) -> None:
        self.status_code = status_code
        self.message = message
        super().__init__(f"Spotify API error {status_code}: {message}")


class SpotifyClient:
    def __init__(self, access_token: str) -> None:
        self._token = access_token
        self._client = httpx.AsyncClient(
            base_url=settings.SPOTIFY_API_BASE,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=10.0,
        )

    async def __aenter__(self) -> "SpotifyClient":
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self._client.aclose()

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        response = await self._client.request(method, path, **kwargs)
        if response.status_code == 429:
            raise SpotifyAPIError(429, "Rate limited by Spotify")
        if response.status_code >= 400:
            try:
                detail = response.json().get("error", {}).get("message", response.text)
            except Exception:
                detail = response.text
            raise SpotifyAPIError(response.status_code, detail)
        return response.json()

    async def get_current_user(self) -> SpotifyUserProfile:
        data = await self._request("GET", "/me")
        return SpotifyUserProfile(**data)

    async def get_track(self, track_id: str) -> SpotifyTrack:
        data = await self._request("GET", f"/tracks/{track_id}")
        return SpotifyTrack(**data)

    async def get_tracks(self, track_ids: list[str]) -> list[SpotifyTrack]:
        # Spotify allows up to 50 track IDs per request
        results = []
        for i in range(0, len(track_ids), 50):
            chunk = track_ids[i:i + 50]
            data = await self._request("GET", "/tracks", params={"ids": ",".join(chunk)})
            results.extend(SpotifyTrack(**t) for t in data["tracks"] if t)
        return results

    async def get_playlist(self, playlist_id: str) -> SpotifyPlaylist:
        data = await self._request("GET", f"/playlists/{playlist_id}", params={"fields": "id,name,description,images,tracks(total),owner"})
        return SpotifyPlaylist(**data)

    async def get_playlist_tracks(self, playlist_id: str, limit: int = 100, offset: int = 0) -> list[SpotifyTrack]:
        data = await self._request(
            "GET",
            f"/playlists/{playlist_id}/tracks",
            params={"limit": limit, "offset": offset, "fields": "items(track(id,name,artists,album,preview_url,duration_ms))"},
        )
        tracks = []
        for item in data.get("items", []):
            track_data = item.get("track")
            if track_data and track_data.get("id"):
                try:
                    tracks.append(SpotifyTrack(**track_data))
                except Exception:
                    pass
        return tracks

    async def get_random_playlist_tracks(self, playlist_id: str, count: int = 50) -> list[SpotifyTrack]:
        """Fetch random tracks with preview URLs from a playlist."""
        playlist = await self.get_playlist(playlist_id)
        total = playlist.track_count

        # Randomly sample offsets to get diverse tracks
        all_tracks: list[SpotifyTrack] = []
        offsets = random.sample(range(0, max(total, 1), 100), min(5, max(1, total // 100)))
        for offset in offsets:
            chunk = await self.get_playlist_tracks(playlist_id, limit=100, offset=offset)
            all_tracks.extend(chunk)

        # Filter to tracks with preview URLs and shuffle
        with_previews = [t for t in all_tracks if t.preview_url]
        random.shuffle(with_previews)
        return with_previews[:count]

    async def search_tracks(self, query: str, limit: int = 20) -> list[SpotifyTrack]:
        data = await self._request("GET", "/search", params={"q": query, "type": "track", "limit": limit})
        tracks = []
        for t in data.get("tracks", {}).get("items", []):
            try:
                tracks.append(SpotifyTrack(**t))
            except Exception:
                pass
        return tracks

    async def search_playlists(self, query: str, limit: int = 10) -> list[SpotifyPlaylist]:
        data = await self._request("GET", "/search", params={"q": query, "type": "playlist", "limit": limit})
        playlists = []
        for p in data.get("playlists", {}).get("items", []):
            try:
                playlists.append(SpotifyPlaylist(**p))
            except Exception:
                pass
        return playlists
