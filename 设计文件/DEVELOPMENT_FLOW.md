# 在线动画项目开发流程

## 1. 文档目标

本文档基于 [PROJECT_DESIGN.md](PROJECT_DESIGN.md) 和 [FRONTEND_WIREFRAMES.md](FRONTEND_WIREFRAMES.md)，给出一份可以直接执行的开发流程。

目标不是再做概念设计，而是明确：

1. 先做什么。
2. 每一阶段要完成哪些前端组件。
3. 每一阶段要完成哪些后端模块。
4. 每一阶段需要提供哪些 API。
5. 前后端如何按顺序联调。

后续开发默认以这份文档为主线推进。

## 1.1 当前销项状态

- [x] 阶段 A：初始化前后端工程
- [x] 阶段 B：数据库与基础模型
- [x] 阶段 C：任务创建与任务查询 API
- [x] 阶段 D：前端静态页面和基础组件
- [x] 阶段 E：下载流程与进度展示
- [x] 阶段 F：文件扫描、树状文件结构、主视频识别
- [x] 阶段 G：媒体处理、OSS 上传、播放地址生成
- [x] 阶段 H：播放页联调与整体收尾

## 2. 开发总原则

这个项目必须按“最短闭环优先”开发，不要一开始把所有能力同时铺开。

开发顺序固定为：

1. 先搭基础工程。
2. 再完成数据库和基础数据模型。
3. 再完成任务创建和任务查询。
4. 再接入 qBittorrent 下载。
5. 再实现文件扫描和树状文件返回。
6. 再实现主视频识别和媒体处理。
7. 再实现 OSS 上传和 CDN 地址落库。
8. 最后完成 WebSocket 进度推送和播放页联调。

原因很简单：

1. 如果任务主链路不先跑通，前端页面再完整也没有意义。
2. 如果没有文件扫描和树结构，后面的主视频识别和播放页就会失真。
3. 如果没有统一 API 契约，前后端会反复返工。

## 3. 目录规划

### 3.1 前端目录

```text
frontend/
  src/
    main.ts
    App.vue
    router/
      index.ts
    stores/
      task.ts
      progress.ts
    api/
      http.ts
      task.ts
      asset.ts
      progress.ts
    views/
      HomeView.vue
      TaskListView.vue
      TaskDetailView.vue
      PlayerView.vue
    components/
      task/
        TaskCreateForm.vue
        TaskTable.vue
        TaskStatusTag.vue
        TaskProgressCard.vue
        TaskTimeline.vue
        TaskFileTree.vue
        TaskAssetSummary.vue
        TaskLogPanel.vue
      player/
        VideoPlayerPanel.vue
    types/
      task.ts
      asset.ts
      file.ts
      websocket.ts
```

### 3.2 后端目录

```text
backend/
  app/
    main.py
    core/
      config.py
      database.py
      websocket_manager.py
    models/
      download_task.py
      task_file.py
      media_asset.py
      task_log.py
    schemas/
      task.py
      file_tree.py
      asset.py
      progress.py
    api/
      task.py
      asset.py
      websocket.py
    services/
      task_service.py
      qbittorrent_service.py
      file_scan_service.py
      file_tree_service.py
      media_select_service.py
      media_process_service.py
      oss_client_service.py
      oss_upload_service.py
      asset_service.py
      progress_service.py
      log_service.py
    workers/
      download_worker.py
      process_worker.py
      upload_worker.py
  alembic/
```

## 4. 开发阶段总览

建议拆成 8 个阶段。

1. 阶段 A：初始化前后端工程
2. 阶段 B：数据库与基础模型
3. 阶段 C：任务创建与任务查询 API
4. 阶段 D：前端静态页面和基础组件
5. 阶段 E：下载流程与进度展示
6. 阶段 F：文件扫描、树状文件结构、主视频识别
7. 阶段 G：媒体处理、OSS 上传、播放地址生成
8. 阶段 H：播放页联调与整体收尾

下面按阶段展开。

## 5. 阶段 A：初始化前后端工程 `[已完成]`

### 5.1 前端任务

初始化 Vue 3 + TypeScript + Element Plus 工程。

需要创建的内容：

1. `main.ts`
2. `App.vue`
3. `router/index.ts`
4. `api/http.ts`
5. `stores/task.ts`
6. `stores/progress.ts`

当前阶段不需要复杂页面逻辑，只要把项目跑起来。

### 5.2 后端任务

初始化 FastAPI 工程。

需要创建的内容：

1. `main.py`
2. `core/config.py`
3. `core/database.py`
4. `api/task.py`
5. `api/asset.py`
6. `api/websocket.py`

### 5.3 当前阶段交付结果

1. 前端可启动。
2. 后端可启动。
3. 前后端基础目录稳定。
4. 环境变量读取通路打通。

销项结果：

1. 已完成 Vue 3 + TypeScript + Element Plus 前端基础工程接入。
2. 已完成 FastAPI 后端基础工程、应用入口和 CORS 配置。
3. 已完成前后端目录结构初始化。

## 6. 阶段 B：数据库与基础模型 `[已完成]`

### 6.1 数据库表

必须先建这 4 张表：

1. `download_tasks`
2. `task_files`
3. `media_assets`
4. `task_logs`

### 6.2 后端模型

需要实现的 SQLAlchemy 模型：

1. `DownloadTask`
2. `TaskFile`
3. `MediaAsset`
4. `TaskLog`

### 6.3 后端 Schema

需要实现的 Pydantic Schema：

1. `TaskCreateRequest`
2. `TaskItemResponse`
3. `TaskDetailResponse`
4. `TaskFileNodeResponse`
5. `TaskFileTreeResponse`
6. `AssetItemResponse`
7. `PlayInfoResponse`
8. `ProgressMessage`

### 6.4 当前阶段交付结果

1. Alembic 初始迁移可执行。
2. 数据库表结构固定。
3. ORM 和 Schema 可直接供 API 使用。

销项结果：

1. 已完成 `download_tasks`、`task_files`、`media_assets`、`task_logs` 四张表的 SQLAlchemy 模型。
2. 已完成任务、文件树、资源、进度相关 Pydantic Schema。
3. 当前本地开发默认使用 SQLite 启动，结构保持与 PostgreSQL 设计一致，后续可切换到 PostgreSQL 连接串。

## 7. 阶段 C：任务创建与任务查询 API `[已完成]`

这一阶段只做“静态任务链路”，先不接下载器。

### 7.1 API 清单

#### 7.1.1 创建任务

- 方法：`POST /tasks`
- 作用：创建任务主记录

请求体：

```json
{
  "taskName": "我的动画合集",
  "magnetUrl": "magnet:?xt=urn:btih:xxxx"
}
```

响应体：

```json
{
  "id": "task-uuid",
  "taskName": "未命名任务",
  "status": "pending",
  "currentStage": "等待开始",
  "downloadProgress": 0,
  "uploadProgress": 0,
  "createdAt": "2026-03-07T10:20:00Z"
}
```

#### 7.1.2 获取任务列表

- 方法：`GET /tasks`
- 作用：列表页展示全部任务

查询参数：

- `page`
- `pageSize`
- `status`
- `keyword`

响应体：

```json
{
  "total": 20,
  "items": [
    {
      "id": "task-uuid",
      "taskName": "动画资源 A",
      "status": "downloading",
      "fileCount": 18,
      "downloadProgress": 45,
      "uploadProgress": 0,
      "updatedAt": "2026-03-07T10:22:00Z"
    }
  ]
}
```

#### 7.1.3 获取任务详情

- 方法：`GET /tasks/{taskId}`
- 作用：详情页展示基础信息、进度、识别结果、日志摘要

#### 7.1.4 获取任务文件树

- 方法：`GET /tasks/{taskId}/files`
- 作用：返回树状文件结构

响应体：

```json
{
  "taskId": "task-uuid",
  "fileTree": [
    {
      "id": "node-1",
      "name": "Season1",
      "type": "directory",
      "path": "Season1",
      "playable": false,
      "selectedAsMain": false,
      "children": [
        {
          "id": "node-2",
          "name": "Episode01.mkv",
          "type": "video",
          "path": "Season1/Episode01.mkv",
          "playable": true,
          "selectedAsMain": true,
          "children": []
        }
      ]
    }
  ]
}
```

#### 7.1.5 获取任务资源列表

- 方法：`GET /tasks/{taskId}/assets`
- 作用：返回处理后资源列表

#### 7.1.6 获取播放信息

- 方法：`GET /assets/{assetId}/play`
- 作用：播放页初始化播放器

响应体：

```json
{
  "assetId": "asset-uuid",
  "taskId": "task-uuid",
  "title": "Episode01",
  "videoUrl": "https://cdn.example.com/anime/task/video/main.mp4",
  "subtitleUrl": "https://cdn.example.com/anime/task/subtitle/default.vtt",
  "posterUrl": "https://cdn.example.com/anime/task/poster/cover.jpg",
  "resolution": "1920x1080",
  "durationSeconds": 1450
}
```

#### 7.1.7 WebSocket 进度订阅

- 路径：`WS /progress`
- 作用：推送任务进度变化

消息体：

```json
{
  "taskId": "task-uuid",
  "status": "downloading",
  "currentStage": "下载中",
  "downloadProgress": 45,
  "uploadProgress": 0,
  "downloadSpeed": 13107200,
  "message": "下载进度更新"
}
```

#### 7.1.8 重试失败任务

- 方法：`POST /tasks/{taskId}/retry`
- 作用：对失败任务按失败阶段发起重试

说明：

1. 仅 `failed` 状态任务可调用。
2. 若失败阶段为 `downloading`，重新进入下载监控；若已有 `torrentHash`，优先复用现有下载任务。
3. 若失败阶段为 `processing`，直接重新进入处理阶段。
4. 若失败阶段为 `uploading`，直接重新进入上传阶段。

响应体：

```json
{
  "id": "task-uuid",
  "taskName": "动画资源 A",
  "status": "pending",
  "currentStage": "准备重试",
  "downloadProgress": 100,
  "uploadProgress": 0,
  "errorMessage": null,
  "errorStage": null
}
```

### 7.2 后端模块

需要实现：

1. `TaskService` `[已完成]`
2. `LogService` `[已完成]`
3. `FileTreeService` `[已完成]`
4. `ProgressService` `[已完成基础版本]`

### 7.3 前端组件

这一阶段先实现最基础页面骨架。

#### 页面

1. `HomeView.vue` `[已完成]`
2. `TaskListView.vue` `[已完成]`
3. `TaskDetailView.vue` `[已完成]`
4. `PlayerView.vue` `[已完成]`

#### 组件

1. `TaskCreateForm.vue` `[已完成]`
2. `TaskTable.vue` `[已完成]`
3. `TaskStatusTag.vue` `[已完成]`
4. `TaskLogPanel.vue` `[已完成]`

### 7.4 当前阶段交付结果

1. 前端可以创建任务。
2. 前端可以查询列表和详情。
3. 详情页可以展示文件树的空壳数据。

销项结果：

1. 已完成 `POST /tasks`。
2. 已完成 `GET /tasks`。
3. 已完成 `GET /tasks/{taskId}`。
4. 已完成 `GET /tasks/{taskId}/files`。
5. 已完成 `GET /tasks/{taskId}/assets`。
6. 已完成 `GET /assets/{assetId}/play`。
7. 已完成 `WS /progress` 基础订阅通道。

## 8. 阶段 D：前端静态页面和基础组件 `[已完成]`

这一阶段重点是按线框图完成页面布局。

### 8.1 首页组件

#### `TaskCreateForm.vue`

状态：`已完成`

职责：

1. 输入磁力链接。
2. 校验输入是否为 magnet 链接。
3. 调用 `POST /tasks`。
4. 创建成功后跳转到详情页。

需要的状态：

1. `magnetUrl`
2. `submitting`
3. `errorMessage`

### 8.2 列表页组件

#### `TaskTable.vue`

状态：`已完成`

职责：

1. 渲染任务列表。
2. 展示状态、文件数、下载进度、上传进度。
3. 提供“详情”和“播放”按钮。

依赖字段：

1. `taskName`
2. `status`
3. `fileCount`
4. `downloadProgress`
5. `uploadProgress`
6. `updatedAt`

#### `TaskStatusTag.vue`

状态：`已完成`

职责：

1. 根据 `status` 显示不同颜色标签。
2. 将 `pending/downloading/processing/uploading/ready/failed` 映射为中文展示。

### 8.3 详情页组件

#### `TaskProgressCard.vue`

状态：`已完成`

职责：

1. 展示下载进度。
2. 展示上传进度。
3. 展示下载速度。
4. 展示已下载大小和总大小。

#### `TaskTimeline.vue`

状态：`已完成`

职责：

1. 展示状态流转。
2. 根据 `currentStage` 高亮当前阶段。

#### `TaskFileTree.vue`

状态：`已完成`

职责：

1. 渲染树状文件结构。
2. 区分目录、视频、字幕、图片和其他文件。
3. 高亮 `selectedAsMain=true` 的视频文件。
4. 标记 `playable=true` 的候选播放文件。

建议使用：

1. Element Plus `el-tree`
2. 自定义节点内容

#### `TaskAssetSummary.vue`

状态：`已完成`

职责：

1. 展示默认主视频。
2. 展示默认字幕。
3. 展示封面。
4. 展示处理后主资源信息。

#### `TaskLogPanel.vue`

状态：`已完成`

职责：

1. 展示任务日志。
2. 区分普通日志与错误日志。

### 8.4 播放页组件

#### `VideoPlayerPanel.vue`

状态：`已完成`

职责：

1. 用 `videoUrl` 初始化播放器。
2. 可选挂载 `subtitleUrl`。
3. 可选显示 `posterUrl`。
4. 暴露播放、暂停、全屏等基础能力。

### 8.5 当前阶段交付结果

1. 页面结构与线框图一致。
2. 组件职责清晰。
3. 等后端真实数据接入即可联调。

销项结果：

1. 已完成首页、新建任务、任务列表、任务详情、播放页的基础 UI。
2. 已完成树状文件面板、资源摘要、日志面板、播放器面板。
3. 已完成前端类型检查和生产构建验证。

## 9. 阶段 E：下载流程与进度展示 `[已完成代码开发]`

这一阶段才接入 qBittorrent。

### 9.1 后端模块

需要实现：

1. `QbittorrentService` `[已完成]`
2. `DownloadWorker` `[已完成]`
3. `ProgressService` `[已完成]`

### 9.2 后端能力

#### `QbittorrentService`

职责：

1. 登录 qBittorrent Web API。
2. 添加磁力链接任务。
3. 查询种子状态。
4. 查询进度、速度、已下载大小。

#### `DownloadWorker`

职责：

1. 轮询 qBittorrent 任务状态。
2. 更新 `download_tasks.status`。
3. 更新 `download_tasks.download_progress`。
4. 更新 `download_tasks.download_speed`。
5. 记录下载阶段日志。

### 9.3 前端联调点

#### 页面

1. `TaskListView.vue`
2. `TaskDetailView.vue`

#### 组件

1. `TaskTable.vue`
2. `TaskProgressCard.vue`
3. `TaskStatusTag.vue`

### 9.4 WebSocket 逻辑

需要实现：

1. 前端建立 `WS /progress` 连接。
2. 根据 `taskId` 更新列表页局部状态。
3. 在详情页实时刷新进度。

### 9.5 当前阶段交付结果

1. 创建任务后可以真正进入下载。
2. 前端能看到实时下载进度。
3. 任务状态可从 `pending` 正常切到 `downloading`。

销项结果：

1. 已完成 qBittorrent 配置接入和 Web API 调用封装。
2. 已完成后台下载 Worker，支持创建任务后自动提交下载并轮询进度。
3. 已完成 WebSocket 进度推送接入详情页、首页和列表页。
4. 已完成下载完成后自动切换到 `processing`，为阶段 F 预留入口。
5. 当前代码已完成，但实际联调仍依赖本地或远程 qBittorrent 服务配置正确。

## 10. 阶段 F：文件扫描、树状文件结构、主视频识别 `[已完成代码开发]`

这一阶段是项目关键点，不能跳过。

### 10.1 后端模块

需要实现：

1. `FileScanService` `[已完成]`
2. `FileTreeService` `[已完成]`
3. `MediaSelectService` `[已完成]`

### 10.2 `FileScanService`

职责：

1. 遍历下载目录。
2. 识别目录和文件。
3. 判断文件类型：video、subtitle、image、other。
4. 写入 `task_files`。

### 10.3 `FileTreeService`

职责：

1. 从 `task_files` 生成树状结构。
2. 提供 `GET /tasks/{taskId}/files` 的返回数据。

### 10.4 `MediaSelectService`

职责：

1. 从多个视频文件中筛选可播放候选。
2. 选择默认主视频。
3. 匹配默认字幕。
4. 识别封面图片。
5. 回写 `selected_as_main` 和关联关系。

### 10.5 选择规则建议

默认主视频筛选建议：

1. 优先体积更大的视频文件。
2. 优先扩展名为 `mkv/mp4`。
3. 排除 `sample`、`trailer`、`preview` 等命名。
4. 同目录下优先匹配同名字幕。

### 10.6 前端联调点

#### 组件

1. `TaskFileTree.vue`
2. `TaskAssetSummary.vue`

#### API

1. `GET /tasks/{taskId}`
2. `GET /tasks/{taskId}/files`
3. `GET /tasks/{taskId}/assets`

### 10.7 当前阶段交付结果

1. 下载完成后可以得到树状文件结构。
2. 详情页可以展示多个视频文件。
3. 系统能标出默认主视频和默认字幕。

销项结果：

1. 已完成下载完成后的自动目录扫描与 `task_files` 落库。
2. 已完成树状文件结构的真实数据返回。
3. 已完成主视频、默认字幕、封面文件的自动识别与标记。
4. 已完成处理阶段的 WebSocket 状态推进，包括扫描文件中、识别主视频中、文件扫描完成待转码。
5. 当前代码已完成，但真实效果依赖下载目录中已存在完整的 BT 文件内容。

## 11. 阶段 G：媒体处理、OSS 上传、播放地址生成 `[已完成代码开发]`

### 11.1 后端模块

需要实现：

1. `MediaProcessService` `[已完成]`
2. `OssClientService` `[已完成]`
3. `OssUploadService` `[已完成]`
4. `AssetService` `[已完成增强]`
5. `UploadWorker` `[已完成]`

### 11.2 `MediaProcessService`

职责：

1. 调用 FFprobe 分析主视频。
2. 调用 FFmpeg 转码为 mp4。
3. 将字幕转为 WebVTT。
4. 生成输出文件路径。
5. 创建 `media_assets` 初始记录。

### 11.3 `OssUploadService`

职责：

1. 为视频、字幕、封面生成 OSS key。
2. 上传本地文件到 OSS。
3. 更新上传进度。
4. 生成 `oss_url` 和 `cdn_url`。

### 11.4 `AssetService`

职责：

1. 写入 `media_assets`。
2. 将字幕、封面和主视频建立关联。
3. 标记 `is_primary`。

### 11.5 API 联调点

#### `GET /tasks/{taskId}/assets`

响应中至少包含：

1. 主视频资源
2. 默认字幕资源
3. 封面资源
4. 其他处理后资源

#### `GET /assets/{assetId}/play`

响应中至少包含：

1. `videoUrl`
2. `subtitleUrl`
3. `posterUrl`
4. `durationSeconds`
5. `resolution`

### 11.6 前端联调点

#### 组件

1. `TaskAssetSummary.vue`
2. `VideoPlayerPanel.vue`

### 11.7 当前阶段交付结果

1. 任务可从 `processing` 进入 `uploading`。
2. 上传完成后可进入 `ready`。
3. 数据库中存在真实 `cdn_url`。

销项结果：

1. 已完成主视频处理逻辑，支持 mp4 直拷贝或依赖 ffmpeg 进行转码。
2. 已完成字幕输出逻辑，支持 vtt 直拷贝、srt 转 vtt，以及在 ffmpeg 可用时处理其他字幕格式。
3. 已完成 OSS 客户端与上传服务，实现资源上传、进度回写和 CDN 地址生成。
4. 已完成 `media_assets` 的生成和替换逻辑，播放页所需资源已可落库。
5. 当前代码已完成，但真实转码与上传效果依赖 ffmpeg 和 OSS 配置可用。

## 12. 阶段 H：播放页联调与整体收尾 `[已完成代码开发]`

### 12.1 前端页面

#### `PlayerView.vue`

职责：

1. 获取播放信息。
2. 初始化播放器。
3. 渲染同任务文件树摘要。
4. 返回任务详情页。

### 12.2 后端 API

必须最终稳定的接口如下：

1. `POST /tasks`
2. `GET /tasks`
3. `GET /tasks/{taskId}`
4. `GET /tasks/{taskId}/files`
5. `GET /tasks/{taskId}/assets`
6. `POST /tasks/{taskId}/retry`
7. `GET /assets/{assetId}/play`
8. `WS /progress`

### 12.3 收尾项

1. 补充错误处理。
2. 补充空状态页面。
3. 补充加载中状态。
4. 校验 ready 和 failed 页面展示。

销项结果：

1. 已完成播放页真实接口接入。
2. 已完成播放页加载态、错误态和文件树展示。
3. 已完成任务详情页在处理、上传、完成阶段的自动刷新。
4. 已完成阶段 G/H 后的开发文档销项。

## 13. 前端 API 文件映射

前端 API 文件建议如下：

### 13.1 `api/task.ts`

应包含方法：

1. `createTask(payload)` -> `POST /tasks`
2. `getTaskList(params)` -> `GET /tasks`
3. `getTaskDetail(taskId)` -> `GET /tasks/{taskId}`
4. `getTaskFiles(taskId)` -> `GET /tasks/{taskId}/files`
5. `getTaskAssets(taskId)` -> `GET /tasks/{taskId}/assets`
6. `retryTask(taskId)` -> `POST /tasks/{taskId}/retry`

### 13.2 `api/asset.ts`

应包含方法：

1. `getPlayInfo(assetId)` -> `GET /assets/{assetId}/play`

### 13.3 `api/progress.ts`

应包含方法：

1. `connectProgressSocket()`
2. `subscribeTaskProgress(taskId)`
3. `unsubscribeTaskProgress(taskId)`

## 14. 开发顺序中的依赖关系

必须遵守以下依赖关系：

1. 没有数据库表，不开始写正式 API。
2. 没有 `GET /tasks/{taskId}`，不开始做详情页联调。
3. 没有 `GET /tasks/{taskId}/files`，不开始做树状文件组件联调。
4. 没有 `GET /assets/{assetId}/play`，不开始做播放页联调。
5. 没有 WebSocket 进度消息，不开始做实时刷新细节。

## 15. 最终开发清单

### 15.1 前端页面

1. `HomeView.vue`
2. `TaskListView.vue`
3. `TaskDetailView.vue`
4. `PlayerView.vue`

### 15.2 前端组件

1. `TaskCreateForm.vue`
2. `TaskTable.vue`
3. `TaskStatusTag.vue`
4. `TaskProgressCard.vue`
5. `TaskTimeline.vue`
6. `TaskFileTree.vue`
7. `TaskAssetSummary.vue`
8. `TaskLogPanel.vue`
9. `VideoPlayerPanel.vue`

### 15.3 后端服务

1. `TaskService`
2. `QbittorrentService`
3. `FileScanService`
4. `FileTreeService`
5. `MediaSelectService`
6. `MediaProcessService`
7. `OssClientService`
8. `OssUploadService`
9. `AssetService`
10. `ProgressService`
11. `LogService`

### 15.4 Worker

1. `DownloadWorker`
2. `ProcessWorker`
3. `UploadWorker`

### 15.5 API

1. `POST /tasks`
2. `GET /tasks`
3. `GET /tasks/{taskId}`
4. `GET /tasks/{taskId}/files`
5. `GET /tasks/{taskId}/assets`
6. `GET /assets/{assetId}/play`
7. `WS /progress`

## 16. 开发建议结论

真正开发时，不要按“页面”单独推进，也不要按“后端”单独推进，而要按下面的链路推进：

1. 任务创建
2. 任务列表和详情
3. 下载进度
4. 文件树
5. 主视频识别
6. 转码
7. 上传
8. 播放

每完成一段，就立刻联调，不要等所有代码写完再一起接。这样才能把返工控制在最小范围内。