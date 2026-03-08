# 在线动画下载与播放工房

一个围绕 BT 磁力链接构建的动画资源处理项目：前端提交任务，后端接入 qBittorrent 下载资源，自动扫描文件、识别主视频、转为浏览器友好的格式，上传到 OSS，并通过 CDN 提供在线播放。

> 本项目仅适用于具备合法授权的资源处理与技术研究场景。

## 项目亮点

- Vue 3 + TypeScript + Element Plus 前端界面，支持任务创建、任务列表、详情跟踪与播放页。
- FastAPI 后端统一管理任务状态、文件树、资源元信息、播放信息和实时进度推送。
- 接入 qBittorrent Web API，支持磁力任务提交、下载状态查询、手动同步下载状态。
- 自动扫描 BT 结果目录，识别视频、字幕、图片与目录结构。
- 自动选择主视频、默认字幕和封面资源。
- 使用 FFmpeg / FFprobe 将资源处理为更适合浏览器播放的格式。
- 上传处理后的资源到阿里云 OSS，并生成 CDN 播放地址。
- 支持失败任务重试，覆盖下载失败、处理失败、上传失败三个阶段。

## 整体流程

```text
前端提交磁力链接
    -> 后端创建任务
    -> qBittorrent 下载
    -> 扫描任务目录
    -> 识别主视频 / 字幕 / 封面
    -> FFmpeg 转码 / 转封装
    -> 上传 OSS
    -> 生成 CDN 地址
    -> 前端在线播放
```

## 技术栈

### 前端

- Vue 3
- TypeScript
- Vite
- Element Plus
- Pinia
- Vue Router
- Axios
- Artplayer

### 后端

- FastAPI
- SQLAlchemy 2.x
- Pydantic Settings
- PostgreSQL
- qBittorrent Web API
- FFmpeg / FFprobe
- 阿里云 OSS Python SDK

## 当前能力

### 已完成

- 新建 BT 下载任务
- 任务列表与最近任务展示
- WebSocket 实时显示下载进度与上传进度
- 下载完成后的树状文件扫描
- 主视频、字幕、封面自动识别
- 浏览器兼容视频输出
- OSS 上传与 CDN 播放
- 任务失败重试
- 手动同步 qBittorrent 下载状态

### 当前约束

- 机器上必须能访问 qBittorrent Web UI。
- 机器上必须可用 FFmpeg / FFprobe，或在环境变量中显式指定路径。
- OSS、CDN、PostgreSQL 需要在后端环境变量中配置完整。

## 目录结构

```text
online-animation/
├─ frontend/        # Vue 3 前端
├─ backend/         # FastAPI 后端
├─ 设计文件/         # 设计文档、流程文档、原型说明
├─ runtime/         # 下载与处理产物目录
└─ README.md
```

## 快速开始

### 0. 后端使用 uv 一键安装依赖

如果你使用 [uv](https://github.com/astral-sh/uv) 管理 Python 环境，可以直接在 `backend` 目录执行：

```powershell
cd backend
uv sync
```

这条命令会根据 `pyproject.toml` 和 `uv.lock` 自动创建或同步虚拟环境，并一次性装齐后端依赖。

如果你希望显式使用 uv 里的 Python 来启动后端，也可以执行：

```powershell
cd backend
uv run python main.py
```

### 1. 启动前端

```powershell
cd frontend
npm install
npm run dev
```

默认开发地址通常为：

```text
http://127.0.0.1:5173
```

### 2. 启动后端

```powershell
cd backend
.\.venv\Scripts\python.exe main.py
```

或使用 uv：

```powershell
cd backend
uv run python main.py
```

默认接口地址：

```text
http://127.0.0.1:8000
```

健康检查：

```text
GET /
```

### 3. 构建前端

```powershell
cd frontend
npm run build
```

## 后端环境变量

后端通过 `backend/.env` 读取配置。以下是核心变量分类。

### 数据库

- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`

### qBittorrent

- `QBT_BASE_URL`
- `QBT_USERNAME`
- `QBT_PASSWORD`
- `QBT_DOWNLOAD_ROOT`
- `QBT_POLL_INTERVAL_SECONDS`

### OSS / CDN

- `OSS_ACCESS_KEY_ID`
- `OSS_ACCESS_KEY_SECRET`
- `OSS_BUCKET_NAME`
- `OSS_ENDPOINT`
- `OSS_REGION`
- `OSS_PUBLIC_URL_BASE`
- `OSS_HOST`
- `CDN_URL_PREFIX`

### 上传优化

- `OSS_CONNECT_TIMEOUT`
- `OSS_SIMPLE_UPLOAD_THRESHOLD_MB`
- `OSS_UPLOAD_PART_SIZE_MB`
- `OSS_UPLOAD_THREADS`
- `OSS_UPLOAD_MAX_RETRIES`

### 媒体处理

- `FFMPEG_PATH`
- `FFPROBE_PATH`

如果 `ffmpeg` 和 `ffprobe` 没有加入系统 PATH，可以直接在 `.env` 中配置绝对路径，例如：

```env
FFMPEG_PATH=C:\ffmpeg\bin\ffmpeg.exe
FFPROBE_PATH=C:\ffmpeg\bin\ffprobe.exe
```

## 主要页面

### 首页

- 创建任务
- 查看最近任务
- 对下载中的任务手动同步 qBittorrent 状态

### 任务列表

- 筛选任务
- 查看下载 / 处理 / 上传状态
- 对失败任务发起重试

### 任务详情

- 查看完整任务信息
- 查看文件树
- 查看资源识别结果
- 查看任务日志
- 手动同步下载状态
- 失败任务重试

### 播放页

- 使用 CDN 地址播放主视频
- 挂载默认字幕
- 展示对应任务文件树

## 常见问题

### 1. qBittorrent 可以打开 Web UI，但后端仍提示无法连接

优先检查：

- `QBT_BASE_URL` 是否填写完整，建议包含协议头，如 `http://10.10.40.232:8080`
- `QBT_USERNAME` / `QBT_PASSWORD` 是否正确
- qBittorrent Web UI 是否已启用

### 2. 下载完成后没有继续处理

可在前端任务详情页点击“同步下载状态”，手动向 qBittorrent 拉取最新快照。如果任务实际上已经下完，会自动切换到处理阶段。

### 3. 处理阶段提示未检测到 ffmpeg

说明当前机器无法找到 `ffmpeg` / `ffprobe`。需要：

- 安装 FFmpeg 并加入 PATH，或
- 在 `backend/.env` 中配置 `FFMPEG_PATH` 和 `FFPROBE_PATH`

### 4. 上传 OSS 速度较慢

当前已支持：

- 小文件直传
- 大文件断点续传
- 上传超时重试

仍可继续通过 `OSS_CONNECT_TIMEOUT`、`OSS_UPLOAD_THREADS`、`OSS_UPLOAD_PART_SIZE_MB` 做微调。

### 5. 有声音但没有画面

通常是源文件虽然是 mp4，但视频编码不适合浏览器直接播放。当前后端会优先把非浏览器友好的 mp4 转为 H.264/AAC 输出。若历史任务已经生成了旧资源，需要重新处理该任务。

## 设计文档

- [项目设计总览](设计文件/PROJECT_DESIGN.md)
- [开发流程](设计文件/DEVELOPMENT_FLOW.md)
- [前端线框](设计文件/FRONTEND_WIREFRAMES.md)

## 开发提示

- 前端构建命令：`npm run build`
- 前端类型检查：`npm run type-check`
- 后端使用 uv 同步依赖：`uv sync`
- 后端使用 uv 启动：`uv run python main.py`
- 后端启动命令建议固定使用项目虚拟环境中的 Python
- 如果热重载调试后任务进度不同步，优先用“同步下载状态”而不是盲目重建任务

## 项目状态

该项目已经完成从“磁力任务提交”到“CDN 在线播放”的主闭环，并具备调试期所需的手动同步、失败重试、上传优化和媒体兼容处理能力。当前仍适合继续沿着以下方向演进：

- 更稳健的 FFmpeg 预检查
- 更细粒度的任务恢复策略
- 更丰富的播放器体验
- 更完善的部署文档与自动化脚本

## 致谢

这个项目的设计、实现与调试，围绕一个很明确的目标展开：把本地 BT 资源处理链路整理成一个可视化、可追踪、可播放的小型在线动画站原型。现在它已经足够作为后续继续打磨的稳定基底。