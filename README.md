# 个人简历网站 — 项目文档

## 目录

- [项目简介](#项目简介)
- [技术栈](#技术栈)
- [快速开始](#快速开始)
- [项目结构](#项目结构)
- [架构设计](#架构设计)
- [路由说明](#路由说明)
- [数据模型](#数据模型)
- [核心功能详解](#核心功能详解)
- [前端实现](#前端实现)
- [样式系统](#样式系统)
- [配置与部署](#配置与部署)

---

## 项目简介

这是一个基于 **Flask** 的轻量级个人简历网站。提供两个核心界面：

- **公开简历页** (`/`) — 访客可查看你的完整简历，支持打印
- **管理后台** (`/admin`) — 密码保护，可在线编辑简历所有字段，实时预览

数据以 **JSON 文件** 存储，无需数据库，便于备份和手动编辑。

---

## 技术栈

| 层面 | 技术 | 说明 |
|------|------|------|
| **后端框架** | Flask 3.1.0 | Python Web 微框架 |
| **模板引擎** | Jinja2 | Flask 内置，支持模板继承、条件渲染、JSON 序列化 |
| **数据存储** | JSON 文件 (`data/resume.json`) | 文件系统即数据库，无额外依赖 |
| **前端样式** | CSS Custom Properties + Flexbox/Grid | 响应式布局，含打印样式 |
| **前端交互** | 原生 JavaScript (Vanilla JS) | 无框架依赖，操作 DOM / AJAX |
| **认证方式** | Session + Cookie | Flask `session` 机制 |
| **HTTP** | RESTful API | `/admin/save` 返回 JSON |

### 依赖

仅一个依赖项：

```txt
Flask==3.1.0
```

安装命令：

```bash
pip install -r requirements.txt
```

---

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 启动开发服务器（调试模式，自动重载）
python app.py

# 3. 访问应用
#    公开简历: http://localhost:5000
#    管理后台: http://localhost:5000/admin
#    默认密码: admin123
```

---

## 项目结构

```
resume/
├── app.py                      # Flask 应用入口，包含所有路由与逻辑
├── requirements.txt            # Python 依赖列表
├── CLAUDE.md                   # 项目开发者指引
│
├── data/
│   └── resume.json             # 唯一数据源，存储全部简历内容
│
├── static/
│   ├── css/
│   │   └── style.css           # 全局样式（简历页 + 管理页 + 登录页）
│   └── js/
│       └── admin.js            # 管理后台交互脚本
│
└── templates/
    ├── base.html               # 基础模板，定义 <head> 与 {%% block content %%}
    ├── index.html              # 公开简历展示页
    ├── admin.html              # 管理后台表单页
    └── login.html              # 登录页面
```

---

## 架构设计

### 整体流程

```
用户请求 → Flask 路由 → 认证检查? → JSON 读写 → Jinja2 模板渲染 → HTTP 响应
                                                         ↕
                                              admin.js (AJAX 收集数据 → POST /admin/save)
```

### 分层说明

```
┌──────────────────────────────────────────────────┐
│                   浏览器端                        │
│  ┌─────────────┐  ┌──────────────────────────┐   │
│  │  index.html  │  │     admin.html           │   │
│  │  (Jinja2渲染) │  │  + admin.js (JS交互)    │   │
│  └─────────────┘  └──────────────────────────┘   │
└──────────────────────────┬───────────────────────┘
                           │ HTTP / AJAX
┌──────────────────────────▼───────────────────────┐
│                    Flask App                     │
│  ┌────────────────────────────────────────────┐  │
│  │                  routes.py                 │  │
│  │  /           → index()    → render index   │  │
│  │  /admin/login  → admin_login()             │  │
│  │  /admin        → admin()      → render admin│ │
│  │  /admin/save   → admin_save() → save_data  │  │
│  │  /admin/export → admin_export() → jsonify  │  │
│  └────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────┐  │
│  │                工具函数                      │  │
│  │  load_data()   ← JSON 读取 + deep_merge    │  │
│  │  save_data()   ← JSON 写入                  │  │
│  │  login_required ← session 装饰器            │  │
│  └────────────────────────────────────────────┘  │
└──────────────────────────┬───────────────────────┘
                           │
┌──────────────────────────▼───────────────────────┐
│                  数据层                           │
│              data/resume.json                    │
└──────────────────────────────────────────────────┘
```

### 关键设计决策

- **深度合并容错** (`deep_merge`)：加载 JSON 时自动补全缺失字段，即使文件损坏或部分写入也不会崩溃
- **全屏覆盖保存**：前端提交整个 JSON 对象，后端直接写入覆盖，不逐字段更新
- **无状态文件存储**：纯文本 JSON，可用任何编辑器修改，也方便 Git 版本控制

---

## 路由说明

| 路由 | 方法 | 认证 | 函数 | 说明 |
|------|------|------|------|------|
| `/` | GET | 否 | `index()` | 渲染公开简历页，从 JSON 加载数据 |
| `/admin/login` | GET, POST | 否 | `admin_login()` | 登录页；POST 验证密码，成功则写入 session |
| `/admin/logout` | GET | 否 | `admin_logout()` | 清除 session，跳转登录页 |
| `/admin` | GET | 是 | `admin()` | 渲染管理后台，传递初始数据给前端 |
| `/admin/save` | POST | 是 | `admin_save()` | 接收 JSON body，写入 resume.json，返回 `{success, message}` |
| `/admin/export` | GET | 是 | `admin_export()` | 导出当前简历数据为 JSON 格式 |

### 认证机制

使用 Flask Session 实现的简单密码保护：

1. 管理员在 `/admin/login` 提交密码
2. 后端与 `ADMIN_PASSWORD` 环境变量（默认 `admin123`）比较
3. 匹配则在 `session['logged_in'] = True`
4. `@login_required` 装饰器拦截 `/admin` 和 `/admin/save` 等受保护路由
5. `/admin/logout` 清除 session

---

## 数据模型

所有简历数据存储在 `data/resume.json`，结构如下：

### 根节点

```jsonc
{
  "personal_info": { ... },   // 个人信息 (对象)
  "education": [...],         // 教育经历 (数组)
  "work_experience": [...],   // 工作经历 (数组)
  "skills": [...],            // 技能 (数组)
  "projects": [...],          // 项目经历 (数组)
  "languages": [...],         // 语言能力 (数组)
  "certifications": [...]     // 证书 (数组)
}
```

### personal_info 字段

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 姓名 |
| `title` | string | 职位/头衔 |
| `email` | string | 邮箱 |
| `phone` | string | 电话 |
| `location` | string | 所在城市 |
| `website` | string | 个人网站 URL |
| `avatar_url` | string | 头像图片 URL |
| `summary` | string | 个人简介 |

### work_experience 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `company` | string | 公司名称 |
| `position` | string | 职位 |
| `start_date` | string | 开始日期 |
| `end_date` | string | 结束日期 |
| `description` | string | 工作描述 |
| `highlights` | string[] | 工作亮点列表 |

### education 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `school` | string | 学校名称 |
| `degree` | string | 学位 |
| `major` | string | 专业 |
| `start_date` | string | 入学日期 |
| `end_date` | string | 毕业日期 |
| `description` | string | 补充描述 |

### skills 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 技能名称 |
| `level` | string | 熟练程度 |

### projects 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 项目名称 |
| `description` | string | 项目描述 |
| `url` | string | 项目链接 (可选) |
| `technologies` | string[] | 使用的技术列表 |

### languages 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 语言名称 |
| `proficiency` | string | 熟练程度 |

### certifications 数组项

| 字段 | 类型 | 说明 |
|------|------|------|
| `name` | string | 证书名称 |
| `issuer` | string | 颁发机构 |
| `date` | string | 获得日期 |

---

## 核心功能详解

### 1. 数据加载与深度合并

```python
def deep_merge(default, loaded):
    """用 loaded 覆盖 default，保留 default 中不存在的键"""
```

每次请求都调用 `load_data()`，它会：

1. 读取 `data/resume.json`
2. 将文件数据与 `DEFAULT_DATA` 进行深度合并
3. 若文件不存在或 JSON 解析失败，返回纯 `DEFAULT_DATA`

这意味着**模板永远有安全的默认字段可访问**，即使 JSON 被清空或删除。

### 2. 管理后台动态表单

admin 页面的表单不是传统 HTML 表单，而是由 JavaScript 动态构建：

1. Flask 将 `resume` 对象序列化为 `INITIAL_DATA` 全局变量
2. `admin.js` 读取该变量，遍历每个数组类型字段
3. 根据预定义的**模板对象**（如 `WORK_EXPERIENCE_TEMPLATE`）生成 HTML
4. 使用 `data-path` / `data-array-*` 属性标记每个输入框
5. 点击"保存"时，`collectFormData()` 扫描所有带 `data-path` 的元素，将值写回 `resumeData` 对象
6. 通过 `fetch()` AJAX POST 到 `/admin/save`

### 3. 嵌套字段寻址

表单使用点号路径访问嵌套 JSON，如 `personal_info.name`：

```javascript
// getNestedValue('personal_info.name') 等价于 data.personal_info.name
function getNestedValue(obj, path) {
    return path.split('.').reduce((o, k) => (o && o[k] !== undefined) ? o[k] : '', obj);
}
```

这样 `data-path="personal_info.email"` 的 `<input>` 就对应 JSON 中 `data.personal_info.email`。

### 4. 子数组支持

工作经历的 "高亮亮点" 和项目技术的 "使用技术" 都是嵌套数组。`admin.js` 通过额外的 `data-sub-index` 属性追踪子数组索引，支持动态增删。

---

## 前端实现

### 公开简历页 (`index.html`)

采用 **Flexbox 双栏布局**：

```
┌──────────────────────────────────────┐
│          简历容器                      │
│  ┌──────────────┐  ┌──────────────┐  │
│  │   Sidebar    │  │  Main Content│  │
│  │  (深色背景)    │  │  (白色背景)   │  │
│  │              │  │              │  │
│  │  • 头像       │  │  • 个人简介   │  │
│  │  • 联系信息    │  │  • 工作经历   │  │
│  │  • 技能       │  │  • 教育经历   │  │
│  │  • 语言能力    │  │  • 项目经历   │  │
│  │  • 证书       │  │              │  │
│  └──────────────┘  └──────────────┘  │
└──────────────────────────────────────┘
```

- Sidebar 使用 `position: sticky` 使其在长内容滚动时固定
- 所有 sections 都用 `{% if %}` 守卫，空数据则不渲染
- 时间线样式的卡片用 `border-left` 实现视觉层次
- 技术标签用 `<span class="tag">` 圆角徽章呈现

### 管理后台页 (`admin.html`)

- 使用 **CSS Grid** (`grid-template-columns: repeat(auto-fill, minmax(220px, 1fr))`) 实现自适应多列表单
- 每个编辑区域封装在 `<fieldset>` + `<legend>` 中
- 数组区域通过 `id="{array_key}-list"` 的 div 作为挂载点
- 底部悬浮大按钮提示最终保存

### 登录页 (`login.html`)

- 居中卡片式设计
- 密码输入框自动聚焦 (`autofocus`)
- 错误消息通过 Jinja2 `if error` 条件显示

---

## 样式系统

### CSS 自定义属性 (CSS Variables)

所有颜色、间距通过 `:root` 集中管理：

```css
:root {
    --color-primary: #2c3e50;    /* 深蓝灰色 */
    --color-accent: #3498db;     /* 蓝色强调色 */
    --color-bg: #f8f9fa;         /* 浅灰背景 */
    --color-white: #ffffff;
    --color-text: #333333;       /* 正文 */
    --color-text-light: #666666; /* 次要文字 */
    --color-border: #e0e0e0;     /* 边框 */
    --color-success: #27ae60;    /* 成功绿 */
    --color-danger: #e74c3c;     /* 危险红 */
    --sidebar-width: 280px;
}
```

### 响应式设计

- 屏幕 ≤ 768px 时，简历布局改为单栏（flex-direction: column）
- 管理后台表单 Grid 变为单列
- Sidebar 在全屏宽度下内联显示

### 打印样式

`@media print` 隐藏阴影、调整边距、`break-inside: avoid` 防止时间线卡片跨页截断。

---

## 配置与部署

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `ADMIN_PASSWORD` | `admin123` | 管理后台访问密码 |
| `SECRET_KEY` | `resume-site-secret-key-change-me` | Flask session 加密密钥 |

启动时设置：

```bash
# Linux / macOS
export ADMIN_PASSWORD=mysecurepassword
export SECRET_KEY=random-secret-key
python app.py

# Windows (CMD)
set ADMIN_PASSWORD=mysecurepassword
set SECRET_KEY=random-secret-key
python app.py
```

### 生产部署建议

1. **使用 WSGI 服务器**：改用 Gunicorn/Uvicorn 而非 `app.run()`
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```
2. **不要使用调试模式**：生产环境关闭 `debug=True`
3. **修改默认密码和密钥**：务必设置强密码
4. **数据备份**：定期备份 `data/resume.json` 文件
5. **HTTPS**：在前端加 Nginx/Caddy 反向代理启用 SSL

---

*文档生成日期：2026-07-23*
