# 流媒体读物

一个基于 Python + Vue3 的在线"流媒体读物"阅读网站，支持文件夹层级展开的书籍目录、阅读界面和语音播放功能。

## 功能特性

1. **文件夹层级目录**：按文件夹层级展开显示书籍目录
2. **阅读界面**：支持上一章/下一章导航
3. **语音标记解析**：自动识别 `[sanyueqi/47bb95b281b7d93d.wav]` 格式的语音标记
4. **API 链接配置**：在设置页面手动输入音频资源的 API 基础链接
5. **自动播放**：当章节包含语音标记时，标题栏显示"自动播放"按钮，点击依次播放所有语音

## 项目结构

```
streaming-reader/
├── backend/                    # Python FastAPI 后端
│   ├── app.py                 # 主应用文件
│   └── requirements.txt       # Python 依赖
├── frontend/                   # Vue3 前端
│   ├── src/
│   │   ├── assets/
│   │   │   └── main.css      # 全局样式
│   │   ├── components/
│   │   │   ├── AudioPlayer.vue    # 音频播放器组件
│   │   │   ├── BookTree.vue       # 目录树组件
│   │   │   ├── ChapterContent.vue # 章节内容组件
│   │   │   └── TreeNode.vue       # 树节点组件
│   │   ├── stores/
│   │   │   └── reader.js     # Pinia 状态管理
│   │   ├── views/
│   │   │   ├── HomeView.vue      # 首页
│   │   │   ├── ReaderView.vue    # 阅读界面
│   │   │   └── SettingsView.vue  # 设置页面
│   │   ├── router/
│   │   │   └── index.js      # 路由配置
│   │   ├── App.vue           # 根组件
│   │   └── main.js           # 入口文件
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 安装与运行

### 环境要求

- Python 3.8+
- Node.js 16+
- npm 或 yarn

### 后端安装

```bash
cd streaming-reader/backend
pip install -r requirements.txt
```

### 前端安装

```bash
cd streaming-reader/frontend
npm install
```

### 运行项目

**方式一：分别启动**

启动后端：
```bash
cd streaming-reader/backend
python app.py
```
后端将运行在 http://localhost:8000

启动前端（新终端）：
```bash
cd streaming-reader/frontend
npm run dev
```
前端将运行在 http://localhost:3000

**方式二：使用启动脚本**

Windows (PowerShell):
```powershell
# 启动后端
Start-Process python -ArgumentList "streaming-reader/backend/app.py"

# 启动前端
cd streaming-reader/frontend
npm run dev
```

## 使用说明

### 1. 配置 API 链接

1. 点击左侧目录顶部的 ⚙️ 设置按钮
2. 在"API 基础链接"输入框中输入音频资源的基础链接
   - 例如：`https://example.com/audio`
3. 点击"保存设置"

配置后，章节中的 `[sanyueqi/47bb95b281b7d93d.wav]` 标记会被转换为：
`https://example.com/audio/sanyueqi/47bb95b281b7d93d.wav`

### 2. 阅读章节

1. 从左侧目录树中选择书籍和章节
2. 点击章节开始阅读
3. 使用顶部的"上一章"和"下一章"按钮切换章节

### 3. 播放语音

1. 当章节包含语音标记时，文字后会显示 `[播放语音]` 按钮
2. 点击按钮播放对应的语音
3. 底部会显示音频播放器，支持播放/暂停、上一个/下一个、进度条

### 4. 自动播放

1. 当章节包含语音标记时，标题栏右侧会显示"自动播放"按钮
2. 点击按钮开始自动播放所有语音
3. 播放完成后自动停止

## API 接口

### GET /api/books
获取书籍目录树结构

### GET /api/chapter/{path}
获取指定章节的内容
- path: 章节文件的相对路径

### GET /api/settings
获取当前设置

### POST /api/settings
更新设置
- 请求体: `{ "api_link": "string" }`

## 技术栈

### 后端
- **框架**: FastAPI
- **语言**: Python 3.8+
- **服务器**: Uvicorn

### 前端
- **框架**: Vue 3
- **构建工具**: Vite
- **路由**: Vue Router 4
- **状态管理**: Pinia
- **HTTP 客户端**: Axios

## 开发说明

### 目录结构说明

- `story/` 目录下的 `XT/` 文件夹是书籍的根目录
- 每个子文件夹代表一本书籍
- 每个 `.txt` 文件代表一个章节

### 语音标记格式

语音标记必须使用以下格式：
```
[sanyueqi/47bb95b281b7d93d.wav]
```

格式说明：
- 方括号 `[]` 包裹
- 包含相对路径（可包含子目录）
- 文件扩展名为 `.wav`

## License

MIT
