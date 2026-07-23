import json
import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)

# -------- 配置 --------
app.secret_key = os.environ.get('SECRET_KEY', 'resume-site-secret-key-change-me')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'resume.json')

# 默认简历数据结构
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


# -------- 数据工具函数 --------
def deep_merge(default, loaded):
    """深度合并：用 loaded 的值覆盖 default，保留 default 中不存在的键"""
    result = dict(default)
    for key, value in loaded.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = deep_merge(result[key], value)
        else:
            result[key] = value
    return result


def load_data():
    """从 JSON 文件加载简历数据，自动补全缺失字段"""
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            loaded = json.load(f)
        return deep_merge(DEFAULT_DATA, loaded)
    except (FileNotFoundError, json.JSONDecodeError):
        return dict(DEFAULT_DATA)


def save_data(data):
    """保存简历数据到 JSON 文件"""
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# -------- 认证装饰器 --------
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated


# -------- 公开路由 --------
@app.route('/')
def index():
    """公开简历展示页"""
    data = load_data()
    return render_template('index.html', resume=data)


# -------- 管理路由 --------
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """管理登录页"""
    error = None
    if request.method == 'POST':
        password = request.form.get('password', '')
        if password == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        error = '密码错误，请重试'
    return render_template('login.html', error=error)


@app.route('/admin/logout')
def admin_logout():
    """退出登录"""
    session.pop('logged_in', None)
    return redirect(url_for('admin_login'))


@app.route('/admin')
@login_required
def admin():
    """管理配置页面"""
    data = load_data()
    return render_template('admin.html', resume=data)


@app.route('/admin/save', methods=['POST'])
@login_required
def admin_save():
    """保存简历数据（AJAX 接口）"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': '没有收到数据'}), 400
        save_data(data)
        return jsonify({'success': True, 'message': '保存成功！'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'}), 500


@app.route('/admin/export')
@login_required
def admin_export():
    """导出简历数据为 JSON"""
    data = load_data()
    return jsonify(data)


# -------- 启动应用 --------
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
