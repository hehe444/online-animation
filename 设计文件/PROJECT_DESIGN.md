# 在线动画项目设计文档

## 1. 项目目标

构建一个可在线播放动画资源的小型 Web 项目，用户在前端输入 BT 磁力链接后，系统完成以下流程：

1. 接收下载任务。
2. 后端下载种子资源。
3. 前端实时查看下载进度。
4. 下载完成后，对视频资源进行整理与转码。
5. 将可播放资源上传到 OSS。
6. 前端实时查看上传进度。
7. 在数据库中记录资源元信息、任务状态和播放地址。
8. OSS 通过 CDN 加速后，前端直接在线播放处理后的资源。

本项目建议仅用于处理具备合法授权的资源。

## 2. 核心业务流程

### 2.1 主流程

1. 用户在前端提交磁力链接。
2. 后端创建任务记录，状态为 `pending`。
3. 下载服务开始拉取 BT 资源，状态改为 `downloading`。
4. 前端通过 WebSocket 或 SSE 实时获取下载进度。
5. 下载完成后，服务扫描任务目录，识别视频、字幕、封面、文件夹等不同类型文件，并构建树状文件结构。
6. 后端从多个视频文件中选出主播放文件，并关联可用字幕、封面等资源。
7. 媒体处理服务将选中的视频转为浏览器友好的格式，并处理字幕。
8. 上传服务将处理后的视频、字幕、封面等文件上传到 OSS，状态改为 `uploading`。
8. 前端继续实时查看上传进度。
9. 上传完成后写入多个资源的 OSS 地址、CDN 地址、媒体时长、清晰度等信息，状态改为 `ready`。
10. 前端通过播放页直接观看资源。

### 2.2 为什么不能只做“下载后直接上传”

BT 动画资源常见格式是 `mkv`、外挂字幕、多个音轨或目录结构复杂的文件集合。浏览器并不能稳定直接播放原始 BT 产物，因此项目设计中必须包含媒体处理环节：

1. 识别主视频文件。
2. 判断是否需要转码或封装转换。
3. 必要时输出 `mp4` 或 `HLS(m3u8 + ts/fmp4)`。
4. 处理字幕文件，供播放器加载。

如果跳过这一步，最终“网页直接观看”这一目标会非常不稳定。

## 3. 主要功能清单

当前阶段只保留项目最核心的功能，先确保“可提交、可下载、可看进度、可播放”这个闭环跑通。

### 3.1 核心功能

1. 输入磁力链接并创建下载任务。
2. 后端接收任务并开始下载 BT 资源。
3. 前端实时显示下载进度。
4. 下载完成后以树状文件结构展示任务内文件，包括视频、字幕、封面和目录。
5. 后端自动识别可播放视频，并确定默认主视频。
6. 将选中的视频处理为浏览器可播放的格式。
7. 上传处理后的视频、字幕和封面到 OSS。
7. 前端实时显示上传进度。
8. 将任务状态、树状文件信息、资源信息和播放地址写入 PostgreSQL。
9. 前端查看任务内文件及可播放资源。
10. 通过 CDN 地址在网页中直接播放视频，并在可用时挂载字幕和封面。

### 3.2 当前阶段不做

1. 多用户系统。
2. 权限管理。
3. 搜索、分类、推荐。
4. 封面抓取。
5. 剧集自动识别。
6. 后台管理系统。
7. 复杂字幕编辑。
8. 多清晰度自适应播放。

## 4. 推荐技术架构

项目建议采用前后端分离，并引入异步任务架构。

### 4.1 整体模块

1. 前端 Web 应用
2. 后端 API 服务
3. 下载服务
4. 媒体处理服务
5. 对象存储上传服务
6. 消息队列与任务调度
7. 数据库
8. Redis 缓存与实时状态
9. OSS + CDN

### 4.2 架构示意

```text
Frontend
  -> Backend API
      -> Database
      -> Redis
      -> Queue
      -> Downloader
      -> Media Processor
      -> OSS Uploader
              -> OSS
              -> CDN

Frontend <-> WebSocket/SSE <-> Backend API
```

## 5. 技术栈建议

### 5.1 前端

- 框架：Vue 3 + TypeScript
- UI 组件库：Element Plus
- 路由：Vue Router
- 状态管理：Pinia
- HTTP：Axios
- 实时通信：WebSocket，备选 SSE
- 播放器：Artplayer 或原生 video

选择原因：

1. Vue 3 适合快速搭建任务列表页、详情页和播放页。
2. Element Plus 可以直接支撑表单、表格、进度条、状态标签等后台型界面。
3. Pinia 和 TypeScript 组合比较轻，适合当前小项目。

### 5.2 后端

- 框架：FastAPI
- API：REST API
- 实时推送：WebSocket
- 数据访问：SQLAlchemy 2.x + Alembic
- 数据校验：Pydantic

选择原因：

1. FastAPI 非常适合构建任务型接口和实时状态接口。
2. Pydantic 适合定义任务创建、状态返回和播放信息等数据结构。
3. SQLAlchemy + Alembic 适合管理 PostgreSQL 表结构演进。

### 5.3 数据库

- PostgreSQL

建议原因：

1. 适合存储任务状态、资源元信息和播放地址。
2. 后续如果增加复杂筛选和日志记录，扩展性也足够。

### 5.4 下载服务

推荐方案：qBittorrent Web API

原因：

1. BT 下载能力成熟稳定。
2. 支持磁力链接添加、任务状态查询、下载速度和进度获取。
3. 后端不需要自己实现底层 BT 协议。

不建议一开始自行用 Node.js 直接实现 BT 下载核心逻辑，因为稳定性、限速、断点续传和状态采集都会增加复杂度。

### 5.5 媒体处理

- FFmpeg
- FFprobe

用途：

1. 检测视频编码、音轨、字幕信息。
2. 将视频转为浏览器兼容格式。
3. 生成 HLS 切片或 mp4 文件。
4. 提取外挂字幕或转为 WebVTT。
5. 从多个文件中识别主视频、字幕和封面。

推荐策略：

1. MVP 阶段优先输出 mp4。
2. 若资源较大或希望更平滑播放，再升级为 HLS。

### 5.6 对象存储与 CDN

- 存储：阿里云 OSS
- 分发：阿里云 CDN

说明：

1. 上传服务写入 OSS 路径。
2. 数据库存储 OSS 原始地址与 CDN 分发地址。
3. 播放页只使用 CDN 地址，避免直接暴露 OSS 源站。

### 5.7 后端与 OSS 交互方案

当前项目里，文件先由后端下载并处理到本地服务器，因此最可行的方案不是前端直传 OSS，而是后端 Worker 直接把本地文件上传到 OSS。

#### 5.7.1 推荐方案

推荐采用以下模式：

1. FastAPI 负责创建任务、更新数据库状态、对外提供查询接口。
2. Worker 在本地拿到转码后的文件路径。
3. Worker 使用阿里云 OSS Python SDK 直接上传本地文件。
4. 上传过程中持续回写进度到 PostgreSQL。
5. FastAPI 通过 WebSocket 把上传进度推送给前端。
6. 上传完成后生成各资源的 OSS 地址和 CDN 地址，并写入 `media_assets`。

这个方案适合当前项目的原因很直接：

1. 文件本身就在后端服务器磁盘上，没必要再绕前端参与上传。
2. 上传控制、失败重试、日志记录都更容易统一管理。
3. 后端可以在上传完成后立刻做校验、落库和状态切换。

#### 5.7.2 不推荐的方案

当前阶段不建议使用“前端拿签名后直传 OSS”的模式，原因是：

1. 前端并不持有已经下载完成的视频文件。
2. 文件源头在后端本地磁盘，前端无法参与这一步。
3. 直传模式更适合用户本地文件上传，不适合当前这类服务端下载产物。

#### 5.7.3 上传链路设计

建议后端与 OSS 的交互流程如下：

1. Worker 从 `media_assets.output_file_path` 读取待上传文件。
2. 根据任务信息和文件类型生成唯一 `oss_key`。
3. 对视频、字幕、封面分别使用 OSS SDK 发起上传。
4. SDK 回调上传进度，Worker 更新 `download_tasks.upload_progress`。
5. FastAPI 将最新进度通过 WebSocket 推给前端。
6. 上传完成后，Worker 分别写入每个资源的 `oss_key`、`oss_url`、`cdn_url`。
7. 将 `download_tasks.status` 更新为 `ready`。

建议时序如下：

```mermaid
sequenceDiagram
  participant Worker
  participant OSS
  participant DB as PostgreSQL
  participant API as FastAPI
  participant FE as Frontend

  Worker->>DB: 更新任务状态为 uploading
  Worker->>OSS: 上传处理后文件
  OSS-->>Worker: 返回分片/上传进度
  Worker->>DB: 更新 upload_progress
  API-->>FE: WebSocket 推送上传进度
  OSS-->>Worker: 上传完成
  Worker->>DB: 写入 oss_key/oss_url/cdn_url
  Worker->>DB: 更新任务状态为 ready
  API-->>FE: WebSocket 推送 ready
```

#### 5.7.4 OSS 对象命名建议

为了后续便于管理和清理，建议统一使用结构化对象路径：

```text
anime/{task_id}/video/main.mp4
anime/{task_id}/subtitle/default.vtt
anime/{task_id}/poster/cover.jpg
anime/{task_id}/raw/episode-01.mkv
```

对象命名建议：

1. 路径中带上 `task_id`，避免重名冲突。
2. 按资源类型分目录，便于后续清理和排查。
3. 不要直接用原始文件名作为最终 key，避免乱码、空格和特殊字符问题。

#### 5.7.5 上传方式建议

根据文件大小，建议分两种处理：

1. 小文件直接简单上传。
2. 大文件使用分片上传。

MVP 阶段建议统一采用分片上传思路，即使一开始只上传 mp4，也更稳妥。原因是动画视频体积通常较大，分片上传更适合处理以下问题：

1. 上传中断后的恢复。
2. 大文件进度统计。
3. 网络抖动下的稳定性。

#### 5.7.6 后端模块拆分建议

FastAPI 侧建议将 OSS 交互拆成独立服务模块，例如：

1. `OssClientService`：封装 OSS SDK 初始化、bucket 获取、基础上传接口。
2. `OssUploadService`：处理对象 key 生成、分片上传、进度回调。
3. `AssetService`：负责上传完成后的资源落库。
4. `ProgressService`：负责将上传进度写库并通过 WebSocket 推送。

这样拆分后，上传逻辑不会和任务接口、下载逻辑混在一起。

#### 5.7.7 配置与鉴权建议

MVP 阶段建议由后端持有 OSS 凭证，并通过环境变量注入：

- `OSS_ENDPOINT`
- `OSS_BUCKET_NAME`
- `OSS_ACCESS_KEY_ID`
- `OSS_ACCESS_KEY_SECRET`
- `OSS_CDN_BASE_URL`

凭证建议：

1. 使用阿里云 RAM 子账号。
2. 只授予目标 Bucket 的必要权限。
3. 不要把凭证暴露给前端。

当前这个项目里，后端持有 OSS 凭证是合理的，因为上传动作完全发生在服务端。

#### 5.7.8 上传完成后的写库策略

上传完成后，建议按以下顺序写库：

1. 更新 `media_assets.oss_key`。
2. 更新 `media_assets.oss_url`。
3. 根据配置拼接 `media_assets.cdn_url`。
4. 更新 `download_tasks.upload_progress = 100`。
5. 更新 `download_tasks.status = ready`。
6. 写入一条 `task_logs` 成功日志。

这样可以保证前端只会在地址完整可用后看到 `ready` 状态。

#### 5.7.9 失败处理建议

后端与 OSS 交互时，最需要明确的是失败处理。

建议规则如下：

1. 上传失败时，任务状态统一改为 `failed`。
2. 在 `download_tasks.error_stage` 中写入 `uploading`。
3. 在 `download_tasks.error_message` 中写入 OSS 返回错误或异常信息。
4. 在 `task_logs` 中记录失败日志。
5. 如果是分片上传失败，优先中止本次上传会话，避免 OSS 残留无效分片。

MVP 阶段可以先不做自动重试，但要把失败原因记录清楚。

#### 5.7.10 地址返回策略

前端页面不应直接使用 `oss_url` 播放，而应统一使用 `cdn_url`。建议约定：

1. `oss_url` 仅后端内部保留，用于排障。
2. `cdn_url` 作为前端最终播放地址。
3. 任务详情接口和播放接口只返回 `cdn_url`。

这样后续即使更换 Bucket 域名、CDN 域名或增加鉴权规则，前端也不需要改动太多。

#### 5.7.11 当前阶段的最终结论

后端与 OSS 的最合适交互方式是：

1. 后端 Worker 持有 OSS 凭证。
2. Worker 直接将本地处理后文件上传到 OSS。
3. 上传进度写入数据库并通过 WebSocket 推送。
4. 上传完成后生成 CDN 地址并落库。
5. 前端只消费后端返回的 `cdn_url`。

这是当前项目最简单、最稳、最符合文件流向的方案。

## 6. 推荐数据模型

当前阶段建议保留 4 张核心表，覆盖“一个任务包含多个文件”的实际情况：

1. `download_tasks`：任务主表，记录整个下载到播放的生命周期。
2. `task_files`：原始文件表，记录 BT 任务下载出的所有文件。
3. `media_assets`：资源表，记录处理后可播放文件的信息。
4. `task_logs`：日志表，记录关键阶段和失败原因。

### 6.1 download_tasks

用途：记录任务状态、进度、来源链接和处理结果。

建议字段如下：

| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| id | uuid | 任务主键 |
| magnet_url | text | 用户提交的磁力链接 |
| torrent_hash | varchar(64) | BT 任务唯一标识，便于关联 qBittorrent |
| task_name | varchar(255) | 任务名称，可取种子名或解析后的标题 |
| status | varchar(32) | 任务当前状态 |
| current_stage | varchar(32) | 当前阶段，用于前端展示 |
| download_progress | numeric(5,2) | 下载进度，范围 0 到 100 |
| upload_progress | numeric(5,2) | 上传进度，范围 0 到 100 |
| total_size | bigint | 总文件大小，单位字节 |
| downloaded_size | bigint | 已下载大小，单位字节 |
| download_speed | bigint | 当前下载速度，单位字节每秒 |
| source_dir | text | 下载原始目录 |
| output_dir | text | 处理后输出目录 |
| error_stage | varchar(32) | 失败发生的阶段 |
| error_message | text | 错误信息 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |
| finished_at | timestamptz | 完成时间 |

状态字段建议固定为以下枚举：

- `pending`：任务已创建，尚未开始下载。
- `downloading`：BT 下载中。
- `processing`：文件扫描、识别主视频、转码处理中。
- `uploading`：文件上传 OSS 中。
- `ready`：任务完成，已可播放。
- `failed`：任务失败。

当前阶段建议前端只围绕 `status` 和 `current_stage` 展示，不要再拆更细的状态树。

### 6.2 task_files

用途：记录一个 BT 任务下载出的所有原始文件和目录结构，供后端识别视频、字幕、封面以及构建树状展示。

建议字段如下：

| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| id | uuid | 文件主键 |
| task_id | uuid | 关联 `download_tasks.id` |
| file_path | text | 相对任务根目录的文件路径 |
| parent_path | text | 父级目录路径，根节点为空 |
| file_name | varchar(255) | 文件名 |
| file_type | varchar(32) | 文件类型，如 video、subtitle、image、directory、other |
| file_ext | varchar(16) | 扩展名，如 mkv、mp4、ass、srt、jpg |
| file_size | bigint | 文件大小，单位字节 |
| is_dir | boolean | 是否目录 |
| depth | integer | 树状层级深度，根目录下文件为 0 |
| sort_index | integer | 同级展示排序值 |
| playable | boolean | 是否可作为候选播放文件 |
| selected_as_main | boolean | 是否被选为主视频 |
| related_video_id | uuid | 若是字幕或封面，可关联主视频文件 id，可为空 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

说明：

1. 这张表记录的是原始下载产物，不是最终上传资源。
2. 一个任务可以对应多条 `task_files` 记录。
3. 后端可先自动识别 `playable=true` 的视频候选，再选出 `selected_as_main=true` 的主视频。
4. 前端展示时不建议直接使用平铺数组，而应根据 `file_path` 和 `parent_path` 组装为树状结构。

### 6.3 media_assets

用途：记录最终处理并上传后的资源信息，一个任务在 MVP 阶段可对应多个资源文件，但通常只有一个主播放视频。

建议字段如下：

| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| id | uuid | 资源主键 |
| task_id | uuid | 关联 `download_tasks.id` |
| source_file_id | uuid | 关联 `task_files.id`，表示来源原始文件 |
| asset_type | varchar(32) | 资源类型，如 video、subtitle、poster |
| title | varchar(255) | 展示标题 |
| source_file_path | text | 原始视频文件路径 |
| output_file_path | text | 转码后文件本地路径 |
| output_format | varchar(32) | 输出格式，如 mp4 |
| duration_seconds | integer | 视频时长，单位秒 |
| resolution | varchar(32) | 分辨率，例如 1920x1080 |
| file_size | bigint | 输出文件大小，单位字节 |
| is_primary | boolean | 是否主播放资源 |
| linked_video_asset_id | uuid | 若为字幕或封面，可关联主视频资源 id，可为空 |
| oss_key | text | OSS 对象 key |
| oss_url | text | OSS 源站地址 |
| cdn_url | text | CDN 播放地址 |
| subtitle_url | text | 字幕地址，可为空 |
| created_at | timestamptz | 创建时间 |
| updated_at | timestamptz | 更新时间 |

说明：

1. 一条 `media_assets` 记录对应一个处理后资源文件。
2. `asset_type=video` 且 `is_primary=true` 的记录是播放页默认使用的主视频。
3. 字幕、封面也可以作为独立资源写入这张表。

### 6.4 task_logs

用途：记录任务关键事件，便于排查问题和展示执行轨迹。

建议字段如下：

| 字段名 | 类型 | 说明 |
| --- | --- | --- |
| id | bigserial | 日志主键 |
| task_id | uuid | 关联 `download_tasks.id` |
| stage | varchar(32) | 所属阶段 |
| level | varchar(16) | 日志级别，如 info、error |
| message | text | 日志内容 |
| created_at | timestamptz | 创建时间 |

推荐记录的阶段值：

- `pending`
- `downloading`
- `processing`
- `uploading`
- `ready`
- `failed`

### 6.4 表关系说明

1. `download_tasks` 是主表。
2. `task_files.task_id` 指向 `download_tasks.id`。
3. `media_assets.task_id` 指向 `download_tasks.id`。
4. `media_assets.source_file_id` 指向 `task_files.id`。
5. `task_logs.task_id` 指向 `download_tasks.id`。
6. 一个任务对应多条 `task_files` 记录、0 到多条 `media_assets` 记录，以及多条日志记录。

### 6.5 树状文件结构建议

由于一个 BT 任务中可能同时出现多个目录和多个视频文件，前端不适合只展示平铺文件列表，建议以后端返回树状结构为主。

建议规则：

1. 目录节点和文件节点统一从 `task_files` 生成。
2. 目录节点 `file_type=directory` 且 `is_dir=true`。
3. 视频、字幕、图片、其他文件作为目录下的叶子节点。
4. 若存在多个视频文件，统一在节点上标记 `playable` 和 `selected_as_main`。

建议接口返回结构示例：

```json
{
  "taskId": "xxx",
  "fileTree": [
    {
      "id": "dir-1",
      "name": "Season1",
      "type": "directory",
      "path": "Season1",
      "children": [
        {
          "id": "file-1",
          "name": "Episode01.mkv",
          "type": "video",
          "path": "Season1/Episode01.mkv",
          "playable": true,
          "selectedAsMain": true,
          "children": []
        },
        {
          "id": "file-2",
          "name": "Episode02.mkv",
          "type": "video",
          "path": "Season1/Episode02.mkv",
          "playable": true,
          "selectedAsMain": false,
          "children": []
        }
      ]
    }
  ]
}
```

当前阶段建议：

1. 后端负责把数据库记录组装成树状结果。
2. 前端直接消费树状结构，避免自行推断目录关系。
3. 若后端已经识别出默认主视频，前端只负责高亮显示，不负责决策。

## 7. 实时进度设计

建议使用 WebSocket 推送任务状态。

### 7.1 推送内容

前端可实时接收以下字段：

- taskId
- status
- downloadProgress
- downloadSpeed
- downloadedSize
- totalSize
- uploadProgress
- currentStage
- errorMessage

### 7.2 进度来源

1. 下载进度来自 qBittorrent API。
2. 上传进度来自 OSS 上传 SDK 回调。
3. 文件扫描阶段来自下载目录遍历和文件识别。
4. 媒体处理进度可按阶段显示，不必一开始追求精确百分比。

建议：MVP 阶段将“媒体处理”显示为阶段型进度，例如：

1. 文件扫描中
2. 识别主视频与字幕中
3. 视频处理中
4. 上传中
5. 已完成

### 7.3 状态流转定义

主状态流转建议固定如下：

1. `pending` -> 创建任务成功。
2. `downloading` -> 成功提交到 qBittorrent 并开始下载。
3. `processing` -> 下载完成，开始扫描文件、识别主视频、处理字幕与转码。
4. `uploading` -> 转码完成，开始上传 OSS。
5. `ready` -> 上传完成，已生成可播放地址。
6. `failed` -> 任一阶段发生不可恢复错误。

失败后的处理建议：

1. 当前阶段先不设计自动重试。
2. 只记录失败阶段和错误原因。
3. 前端展示失败状态和错误消息即可。

### 7.4 状态流转图

```mermaid
stateDiagram-v2
  [*] --> pending: 创建任务
  pending --> downloading: 提交下载成功
  downloading --> processing: 下载完成
  processing --> uploading: 转码完成
  uploading --> ready: 上传完成

  pending --> failed: 创建或提交下载失败
  downloading --> failed: 下载失败
  processing --> failed: 文件识别或转码失败
  uploading --> failed: 上传失败

  ready --> [*]
  failed --> [*]
```

### 7.5 阶段展示建议

为了让前端展示更直接，建议将 `status` 和 `current_stage` 分开：

| status | current_stage 示例 | 前端展示建议 |
| --- | --- | --- |
| pending | 等待开始 | 灰色 |
| downloading | 下载中 | 蓝色进度条 |
| processing | 扫描文件中 / 识别主视频中 / 视频转码中 | 橙色状态标签 |
| uploading | 上传 OSS 中 | 蓝色进度条 |
| ready | 已完成 | 绿色标签 |
| failed | 下载失败 / 转码失败 / 上传失败 | 红色错误标签 |

## 8. 播放方案设计

### 8.1 MVP 推荐

优先支持以下播放格式：

1. mp4
2. HLS(m3u8)
3. WebVTT 字幕

### 8.2 播放页能力

1. 视频播放
2. 默认字幕挂载
3. 资源文件信息展示
4. 播放历史记录，后续可扩展

### 8.3 关键注意点

如果源资源是 `mkv + ass`，直接浏览器播放兼容性较差。较稳妥的路径是：

1. 服务端转为 `mp4 + webvtt`
2. 或转为 `HLS + webvtt`
3. 如果一个 BT 任务中存在多个视频文件，需先确定默认主播放文件。

## 9. API 设计草案

### 9.1 任务接口

- `POST /tasks` 创建任务
- `GET /tasks` 获取任务列表
- `GET /tasks/:id` 获取任务详情

### 9.2 资源接口

- `GET /assets/:id` 获取资源详情
- `GET /assets/:id/play` 获取播放信息

### 9.3 文件接口

- `GET /tasks/:id/files` 获取任务内原始文件树
- `GET /tasks/:id/assets` 获取任务对应的处理后资源列表

文件接口建议直接返回树状结构，而不是平铺数组。

### 9.4 实时接口

- `WS /progress` 订阅任务进度

## 10. 目录结构建议

### 10.1 前端

```text
frontend/
  src/
    views/
  components/
    router/
    stores/
    api/
  services/
  types/
```

### 10.2 后端

```text
backend/
  src/
    api/
    models/
    schemas/
    services/
    workers/
    core/
  alembic/
```

## 11. 部署建议

开发环境建议采用 Docker Compose 管理依赖：

1. PostgreSQL
2. qBittorrent
3. 后端服务
4. 前端服务

生产环境建议拆分：

1. Web 前端服务
2. API 服务
3. Worker 服务
4. PostgreSQL
5. OSS + CDN

说明：下载、转码、上传都偏重后台任务，不建议全部挤在单体 Web 进程里执行。

## 12. MVP 范围建议

第一阶段只做最小闭环，避免一开始做得过重。

### 12.1 MVP 必做

1. 提交磁力链接。
2. 后端创建任务。
3. qBittorrent 下载。
4. 前端实时显示下载进度。
5. 下载完成后扫描文件列表。
6. 自动识别主视频、字幕和封面。
7. 将主视频转成 mp4。
8. 上传视频、字幕和封面到 OSS。
8. 前端实时显示上传进度。
9. 数据库存储树状文件信息和播放地址。
10. 页面直接播放主视频。

## 13. 当前推荐方案结论

为了最快做出稳定可演示版本，建议采用以下组合：

- 前端：Vue 3 + TypeScript + Element Plus
- 后端：FastAPI + SQLAlchemy + Alembic
- 下载：qBittorrent Web API
- 媒体处理：FFmpeg
- 存储：阿里云 OSS
- 分发：阿里云 CDN
- 实时通信：WebSocket

这是一个比较稳的工程方案，原因在于：

1. 前端界面可以快速搭建，适合做任务列表、进度展示和播放页。
2. FastAPI 比较适合构建轻量但清晰的任务型后端。
3. 能覆盖“输入磁力链接 -> 下载多个文件 -> 识别视频/字幕/封面 -> 上传 -> CDN 播放 -> 前端看进度”的最小闭环。

## 14. 下一步建议

设计阶段完成后，建议按以下顺序继续：

1. 先把主要功能对应的数据表和状态流转图确定下来。
2. 再初始化 Vue 3 和 FastAPI 项目骨架。
3. 然后接入 qBittorrent、PostgreSQL 和 OSS。
4. 最后实现任务闭环和前端实时进度展示。