"""简历数据加载/保存工具函数（app.py 和 build_static.py 共用）"""

import json
import os

# ── 默认简历数据结构 ──────────────────────────────────────────────
DEFAULT_DATA = {
    "personal_info": {
        "name": "", "title": "", "email": "", "phone": "",
        "location": "", "website": "", "avatar_url": "", "summary": ""
    },
    "education": [],
    "work_experience": [],
    "skills": [],
    "projects": [],
    "languages": [],
    "certifications": []
}

DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'data', 'resume.json'
)


def deep_merge(default: dict, loaded: dict) -> dict:
    """深度合并：用 loaded 的值覆盖 default，保留 default 中不存在的键"""
    result = dict(default)
    for key, value in loaded.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_data() -> dict:
    """从 JSON 文件加载简历数据，自动补全缺失字段"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        return deep_merge(DEFAULT_DATA, loaded)
    except (FileNotFoundError, json.JSONDecodeError):
        return dict(DEFAULT_DATA)


def save_data(data: dict) -> None:
    """保存简历数据到 JSON 文件"""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
