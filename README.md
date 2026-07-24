# 个人简历网站

## 概述

一个基于 Flask 的个人简历网站，数据存储在 JSON 文件中，无需数据库。同时支持本地开发运行和 GitHub Pages 静态部署。

## 功能

- **公开简历页** — 访客可查看完整简历，支持打印
- **管理后台** — 密码保护，可在线编辑简历所有字段
- **静态部署** — 一键构建为纯静态页面，部署到 GitHub Pages

## 快速开始

### 本地开发

```bash
pip install -r requirements.txt
python app.py
# 访问 http://localhost:5000
```

编辑数据修改 `data/resume.json` 或通过 `/admin` 后台在线编辑。

### 构建静态站点（GitHub Pages）

```bash
pip install Jinja2
python scripts/build_static.py clean
```

构建产物在 `dist/`，由 `.github/workflows/deploy.yml` 自动部署到 GitHub Pages。

## 项目结构

```
├── app.py                      # Flask 应用入口
├── utils.py                    # 公共数据工具函数
├── requirements.txt            # Python 依赖 (Flask)
├── data/resume.json            # 简历数据源
├── static/                     # 静态资源 (CSS / JS)
├── templates/                  # Jinja2 模板
│   ├── base.html
│   ├── index.html              # 公开简历页
│   ├── admin.html              # 管理后台
│   └── login.html              # 登录页
├── scripts/build_static.py     # 静态站点构建脚本
├── dist/                       # 构建产物（不提交）
└── .github/workflows/          # GitHub Actions CI/CD
```

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `ADMIN_PASSWORD` | `admin123` | 管理后台访问密码 |
| `SECRET_KEY` | `resume-site-secret-key` | Flask session 密钥 |

```bash
export ADMIN_PASSWORD=my_secure_password
python app.py
```

## 部署

- **GitHub Pages**: 推送至 `master` 分支后自动触发部署
- **生产环境**: 建议使用 Gunicorn + Nginx 反向代理 + HTTPS
