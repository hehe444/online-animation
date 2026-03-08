from __future__ import annotations

import oss2

from app.core.config import settings


class OssClientService:
    def create_client(self) -> oss2.Bucket:
        if not all([settings.oss_access_key_id, settings.oss_access_key_secret, settings.oss_bucket_name, settings.oss_endpoint]):
            raise RuntimeError("OSS 配置不完整，无法创建客户端")

        auth = oss2.Auth(settings.oss_access_key_id, settings.oss_access_key_secret)
        endpoint = settings.oss_endpoint
        if endpoint.startswith("http://") or endpoint.startswith("https://"):
            endpoint_url = endpoint
        else:
            endpoint_url = f"https://{endpoint}"
        return oss2.Bucket(
            auth,
            endpoint_url,
            settings.oss_bucket_name,
            connect_timeout=settings.oss_connect_timeout,
        )