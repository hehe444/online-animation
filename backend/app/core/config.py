from pathlib import Path

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Online Animation API"
    api_prefix: str = "/api"
    database_url: str | None = None
    db_name: str = Field(default="online_animation", alias="DB_NAME")
    db_user: str = Field(default="postgres", alias="DB_USER")
    db_password: str = Field(default="postgres", alias="DB_PASSWORD")
    db_host: str | None = Field(default=None, alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    sql_echo: bool = False
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
    oss_cdn_base_url: str = Field(default="https://cdn.example.com", alias="CDN_URL_PREFIX")
    download_root: str = Field(default="./runtime/downloads", alias="DOWNLOAD_ROOT")
    output_root: str = Field(default="./runtime/outputs", alias="OUTPUT_ROOT")
    ffmpeg_path: str | None = Field(default=None, alias="FFMPEG_PATH")
    ffprobe_path: str | None = Field(default=None, alias="FFPROBE_PATH")
    qbt_base_url: str = Field(default="http://127.0.0.1:8080", alias="QBT_BASE_URL")
    qbt_username: str = Field(default="admin", alias="QBT_USERNAME")
    qbt_password: str = Field(default="adminadmin", alias="QBT_PASSWORD")
    qbt_download_root: str | None = Field(default=None, alias="QBT_DOWNLOAD_ROOT")
    qbt_poll_interval_seconds: int = Field(default=2, alias="QBT_POLL_INTERVAL_SECONDS")
    oss_access_key_id: str | None = Field(default=None, alias="OSS_ACCESS_KEY_ID")
    oss_access_key_secret: str | None = Field(default=None, alias="OSS_ACCESS_KEY_SECRET")
    oss_bucket_name: str | None = Field(default=None, alias="OSS_BUCKET_NAME")
    oss_endpoint: str | None = Field(default=None, alias="OSS_ENDPOINT")
    oss_region: str | None = Field(default=None, alias="OSS_REGION")
    oss_public_url_base: str | None = Field(default=None, alias="OSS_PUBLIC_URL_BASE")
    oss_host: str | None = Field(default=None, alias="OSS_HOST")
    oss_connect_timeout: int = Field(default=300, alias="OSS_CONNECT_TIMEOUT")
    oss_simple_upload_threshold_mb: int = Field(default=64, alias="OSS_SIMPLE_UPLOAD_THRESHOLD_MB")
    oss_upload_part_size_mb: int = Field(default=4, alias="OSS_UPLOAD_PART_SIZE_MB")
    oss_upload_threads: int = Field(default=2, alias="OSS_UPLOAD_THREADS")
    oss_upload_max_retries: int = Field(default=3, alias="OSS_UPLOAD_MAX_RETRIES")

    @model_validator(mode="after")
    def build_derived_config(self) -> "Settings":
        if not self.database_url:
            if self.db_host:
                self.database_url = (
                    f"postgresql+psycopg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
                )
            else:
                self.database_url = "sqlite:///./online_animation.db"

        if self.qbt_base_url and "://" not in self.qbt_base_url:
            self.qbt_base_url = f"http://{self.qbt_base_url}"

        self.qbt_base_url = self.qbt_base_url.rstrip("/")

        if not self.qbt_download_root:
            self.qbt_download_root = self.download_root

        Path(self.download_root).mkdir(parents=True, exist_ok=True)
        Path(self.output_root).mkdir(parents=True, exist_ok=True)
        return self

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()