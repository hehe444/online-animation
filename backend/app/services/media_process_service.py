from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.download_task import DownloadTask
from app.services.asset_service import AssetService


class MediaProcessService:
    def __init__(self) -> None:
        self.asset_service = AssetService()

    def _ffmpeg_command(self) -> str | None:
        return settings.ffmpeg_path or shutil.which("ffmpeg")

    def _ffprobe_command(self) -> str | None:
        return settings.ffprobe_path or shutil.which("ffprobe")

    def _ffmpeg_exists(self) -> bool:
        return self._ffmpeg_command() is not None

    def _ffprobe_exists(self) -> bool:
        return self._ffprobe_command() is not None

    def _run_command(self, command: list[str]) -> None:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def _ensure_output_dir(self, task_id: str) -> Path:
        output_dir = Path(settings.output_root) / task_id
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir

    def _probe_media(self, media_path: Path) -> dict[str, int | str | None]:
        if not self._ffprobe_exists():
            return {
                "duration_seconds": None,
                "resolution": None,
                "video_codec": None,
                "audio_codec": None,
            }
        command = [
            self._ffprobe_command() or "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_streams",
            "-show_format",
            str(media_path),
        ]
        result = subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        payload = json.loads(result.stdout or "{}")
        duration_seconds = None
        resolution = None
        video_codec = None
        audio_codec = None
        if payload.get("format", {}).get("duration"):
            duration_seconds = int(float(payload["format"]["duration"]))
        for stream in payload.get("streams", []):
            if stream.get("codec_type") == "video":
                video_codec = stream.get("codec_name")
                width = stream.get("width")
                height = stream.get("height")
                if width and height:
                    resolution = f"{width}x{height}"
            elif stream.get("codec_type") == "audio" and audio_codec is None:
                audio_codec = stream.get("codec_name")
        return {
            "duration_seconds": duration_seconds,
            "resolution": resolution,
            "video_codec": video_codec,
            "audio_codec": audio_codec,
        }

    def _is_browser_friendly_mp4(self, source_path: Path) -> bool:
        if source_path.suffix.lower() != ".mp4":
            return False
        media_info = self._probe_media(source_path)
        video_codec = str(media_info.get("video_codec") or "").lower()
        audio_codec = str(media_info.get("audio_codec") or "").lower()
        return video_codec in {"h264", "avc1"} and audio_codec in {"", "aac", "mp3"}

    def _process_video(self, source_path: Path, output_dir: Path) -> Path:
        target_path = output_dir / "main.mp4"
        if self._is_browser_friendly_mp4(source_path):
            shutil.copy2(source_path, target_path)
            return target_path
        if not self._ffmpeg_exists():
            raise RuntimeError(
                "未检测到 ffmpeg，无法将当前视频转码为浏览器可播放的 H.264/AAC mp4。"
                "请安装 ffmpeg 并加入系统 PATH，或在 backend/.env 中配置 FFMPEG_PATH 和 FFPROBE_PATH。"
            )
        command = [
            self._ffmpeg_command() or "ffmpeg",
            "-y",
            "-i",
            str(source_path),
            "-movflags",
            "+faststart",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(target_path),
        ]
        self._run_command(command)
        return target_path

    def _convert_srt_to_vtt(self, source_path: Path, target_path: Path) -> Path:
        content = source_path.read_text(encoding="utf-8", errors="ignore")
        lines = ["WEBVTT", ""]
        for line in content.splitlines():
            lines.append(line.replace(",", ".") if "-->" in line else line)
        target_path.write_text("\n".join(lines), encoding="utf-8")
        return target_path

    def _process_subtitle(self, source_path: Path, output_dir: Path) -> Path | None:
        target_path = output_dir / "default.vtt"
        suffix = source_path.suffix.lower()
        if suffix == ".vtt":
            shutil.copy2(source_path, target_path)
            return target_path
        if suffix == ".srt":
            return self._convert_srt_to_vtt(source_path, target_path)
        if self._ffmpeg_exists():
            command = [self._ffmpeg_command() or "ffmpeg", "-y", "-i", str(source_path), str(target_path)]
            self._run_command(command)
            return target_path
        return None

    def _process_poster(self, source_path: Path, output_dir: Path) -> Path:
        target_path = output_dir / f"cover{source_path.suffix.lower() or '.jpg'}"
        shutil.copy2(source_path, target_path)
        return target_path

    def process_primary_media(self, db: Session, task: DownloadTask) -> list:
        primary_file, subtitle_file, poster_file = self.asset_service.get_selected_files(db, task.id)
        if primary_file is None:
            raise RuntimeError("未识别到主视频文件，无法进入转码阶段")

        output_dir = self._ensure_output_dir(task.id)
        task.output_dir = str(output_dir)

        primary_source = Path(self.asset_service.build_task_file_path(task.source_dir, primary_file) or "")
        if not primary_source.exists():
            raise FileNotFoundError(f"主视频文件不存在: {primary_source}")

        video_output = self._process_video(primary_source, output_dir)
        media_info = self._probe_media(video_output)

        payloads = [
            {
                "source_file_id": primary_file.id,
                "asset_type": "video",
                "title": primary_file.file_name,
                "source_file_path": str(primary_source),
                "output_file_path": str(video_output),
                "output_format": "mp4",
                "duration_seconds": media_info.get("duration_seconds"),
                "resolution": media_info.get("resolution"),
                "file_size": video_output.stat().st_size,
                "is_primary": True,
                "link_to_primary": False,
            }
        ]

        if subtitle_file is not None:
            subtitle_source_str = self.asset_service.build_task_file_path(task.source_dir, subtitle_file)
            if subtitle_source_str:
                subtitle_source = Path(subtitle_source_str)
                if subtitle_source.exists():
                    subtitle_output = self._process_subtitle(subtitle_source, output_dir)
                    if subtitle_output is not None and subtitle_output.exists():
                        payloads.append(
                            {
                                "source_file_id": subtitle_file.id,
                                "asset_type": "subtitle",
                                "title": subtitle_file.file_name,
                                "source_file_path": str(subtitle_source),
                                "output_file_path": str(subtitle_output),
                                "output_format": "vtt",
                                "duration_seconds": None,
                                "resolution": None,
                                "file_size": subtitle_output.stat().st_size,
                                "is_primary": False,
                                "link_to_primary": True,
                            }
                        )

        if poster_file is not None:
            poster_source_str = self.asset_service.build_task_file_path(task.source_dir, poster_file)
            if poster_source_str:
                poster_source = Path(poster_source_str)
                if poster_source.exists():
                    poster_output = self._process_poster(poster_source, output_dir)
                    payloads.append(
                        {
                            "source_file_id": poster_file.id,
                            "asset_type": "poster",
                            "title": poster_file.file_name,
                            "source_file_path": str(poster_source),
                            "output_file_path": str(poster_output),
                            "output_format": poster_output.suffix.lstrip("."),
                            "duration_seconds": None,
                            "resolution": None,
                            "file_size": poster_output.stat().st_size,
                            "is_primary": False,
                            "link_to_primary": True,
                        }
                    )

        assets = self.asset_service.replace_task_assets(db, task.id, payloads)
        db.flush()
        return assets