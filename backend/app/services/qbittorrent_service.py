from __future__ import annotations

from urllib.parse import parse_qs, unquote, urlparse

import httpx

from app.core.config import settings


class QbittorrentService:
    def __init__(self) -> None:
        self.base_url = settings.qbt_base_url.rstrip("/")
        self.username = settings.qbt_username
        self.password = settings.qbt_password
        self.download_root = settings.qbt_download_root or settings.download_root

    def _client(self) -> httpx.Client:
        return httpx.Client(base_url=self.base_url, timeout=30.0, follow_redirects=True, trust_env=False)

    def _build_connection_error_message(self, exc: Exception) -> str:
        return (
            "无法连接 qBittorrent Web API。"
            f"当前地址: {self.base_url}。"
            "请检查 qBittorrent 是否已启动、Web UI 是否已开启，"
            "以及 backend/.env 中的 QBT_BASE_URL、QBT_USERNAME、QBT_PASSWORD 是否正确。"
            f"原始错误: {exc}"
        )

    def parse_torrent_hash(self, magnet_url: str) -> str | None:
        parsed = urlparse(magnet_url)
        query = parse_qs(parsed.query)
        xt_values = query.get("xt", [])
        for xt_value in xt_values:
            decoded = unquote(xt_value)
            if decoded.startswith("urn:btih:"):
                return decoded.split(":")[-1].lower()
        return None

    def _login(self, client: httpx.Client) -> None:
        try:
            response = client.post(
                "/api/v2/auth/login",
                data={
                    "username": self.username,
                    "password": self.password,
                },
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(self._build_connection_error_message(exc)) from exc

        if response.text.strip() != "Ok.":
            raise RuntimeError(
                "qBittorrent 登录失败，请检查 backend/.env 中的 QBT_USERNAME 和 QBT_PASSWORD 是否正确。"
            )

    def add_task(self, magnet_url: str, save_path: str | None = None) -> str:
        torrent_hash = self.parse_torrent_hash(magnet_url)
        if not torrent_hash:
            raise ValueError("无法从磁力链接解析 torrent hash")

        with self._client() as client:
            self._login(client)
            try:
                response = client.post(
                    "/api/v2/torrents/add",
                    data={
                        "urls": magnet_url,
                        "savepath": save_path or self.download_root,
                        "paused": "false",
                    },
                )
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise RuntimeError(self._build_connection_error_message(exc)) from exc

        return torrent_hash

    def get_torrent_info(self, torrent_hash: str) -> dict | None:
        with self._client() as client:
            self._login(client)
            try:
                response = client.get("/api/v2/torrents/info", params={"hashes": torrent_hash})
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise RuntimeError(self._build_connection_error_message(exc)) from exc
            payload = response.json()
            if not payload:
                return None
            return payload[0]

    def delete_task(self, torrent_hash: str, delete_files: bool = False) -> None:
        with self._client() as client:
            self._login(client)
            try:
                response = client.post(
                    "/api/v2/torrents/delete",
                    data={
                        "hashes": torrent_hash,
                        "deleteFiles": "true" if delete_files else "false",
                    },
                )
                response.raise_for_status()
            except httpx.HTTPError as exc:
                raise RuntimeError(self._build_connection_error_message(exc)) from exc

    def get_download_snapshot(self, torrent_hash: str) -> dict | None:
        info = self.get_torrent_info(torrent_hash)
        if info is None:
            return None

        progress = round(float(info.get("progress", 0)) * 100, 2)
        state = str(info.get("state", "unknown"))
        is_completed = progress >= 100 or state in {"uploading", "stalledUP", "pausedUP", "queuedUP", "forcedUP"}

        return {
            "torrent_hash": str(info.get("hash", torrent_hash)).lower(),
            "name": info.get("name") or "未命名任务",
            "progress": progress,
            "state": state,
            "download_speed": int(info.get("dlspeed", 0) or 0),
            "downloaded_size": int(info.get("downloaded", 0) or 0),
            "total_size": int(info.get("total_size", 0) or 0),
            "save_path": info.get("save_path") or self.download_root,
            "content_path": info.get("content_path") or None,
            "is_completed": is_completed,
        }