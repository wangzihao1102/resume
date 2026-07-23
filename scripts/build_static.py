"""
将 Jinja2 模板渲染为静态 HTML，供 GitHub Pages 使用。

用法:
    python scripts/build_static.py       # 构建到 dist/
    python scripts/build_static.py clean  # 先清空 dist/
"""
import os
import sys
import shutil
import json
from jinja2 import Environment, FileSystemLoader, pass_context

# 项目根目录
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(ROOT, 'templates')
STATIC_DIR = os.path.join(ROOT, 'static')
OUTPUT_DIR = os.path.join(ROOT, 'dist')


def load_resume_data():
    """从 data/resume.json 加载简历数据（与 app.py 的 load_data 逻辑一致）"""
    data_file = os.path.join(ROOT, 'data', 'resume.json')
    try:
        with open(data_file, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        loaded = {}

    default = {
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
    return deep_merge(default, loaded)


def deep_merge(default, loaded):
    """深度合并：用 loaded 覆盖 default"""
    result = dict(default)
    for key, value in loaded.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


@pass_context
def url_for(ctx, endpoint, **kwargs):
    """模拟 Flask 的 url_for，用于渲染静态资源路径"""
    if endpoint == 'static':
        filename = kwargs.get('filename', '')
        return '/static/' + filename
    # 默认页面直接映射为文件名
    return '/' + endpoint + '.html'


def build_html(name, template_filename, context):
    """渲染单个 Jinja2 模板并写入文件"""
    env = Environment(loader=FileSystemLoader(TEMPLATE_DIR))
    env.globals['url_for'] = url_for
    template = env.get_template(template_filename)
    html = template.render(**context)
    output_path = os.path.join(OUTPUT_DIR, name)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  -> {output_path}")


def main():
    clean = 'clean' in sys.argv

    # 清理输出目录
    if clean and os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    elif not clean and os.path.exists(OUTPUT_DIR):
        # 删除旧的 .html 文件但保留目录结构
        for root, dirs, files in os.walk(OUTPUT_DIR):
            for f in files:
                if f.endswith('.html'):
                    os.remove(os.path.join(root, f))

    print(f"Loading resume data from {os.path.join(ROOT, 'data/resume.json')}...")
    resume = load_resume_data()
    print(f"Loaded: {resume['personal_info']['name']} - {resume['personal_info']['title']}\n")

    # 渲染页面
    print("Building static pages:")
    build_html('index.html', 'index.html', {'resume': resume})
    print()

    # 复制静态资源
    print("Copying static files:")
    dest_static = os.path.join(OUTPUT_DIR, 'static')
    if os.path.exists(STATIC_DIR):
        if os.path.exists(dest_static):
            shutil.rmtree(dest_static)
        shutil.copytree(STATIC_DIR, dest_static)
        print(f"  -> {dest_static}/")
    print()

    print(f"Done! Static site ready at dist/")
    print(f"Deploy to: https://wangzihao1102.github.io/resume/")


if __name__ == '__main__':
    main()
