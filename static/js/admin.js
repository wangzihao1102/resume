/**
 * 简历管理后台 - 交互脚本
 */

// ===== 工具函数 =====

const escapeHtml = (() => {
    const map = {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'};
    return (str) => str.replace(/[&<>"']/g, (ch) => map[ch]);
})();

// ===== 数组项模板 =====
const WORK_EXPERIENCE_TEMPLATE = {
    company: '', position: '', start_date: '', end_date: '',
    description: '', highlights: ['']
};
const EDUCATION_TEMPLATE = {
    school: '', degree: '', major: '', start_date: '', end_date: '', description: ''
};
const SKILL_TEMPLATE = { name: '', level: '' };
const PROJECT_TEMPLATE = {
    name: '', description: '', url: '', technologies: ['']
};
const LANGUAGE_TEMPLATE = { name: '', proficiency: '' };
const CERTIFICATION_TEMPLATE = { name: '', issuer: '', date: '' };

// 字段标签映射
const FIELD_LABELS = {
    work_experience: {
        company: '公司名称', position: '职位', start_date: '开始日期', end_date: '结束日期',
        description: '工作描述', highlights: '工作亮点'
    },
    education: {
        school: '学校名称', degree: '学位', major: '专业',
        start_date: '开始日期', end_date: '结束日期', description: '描述'
    },
    skills: { name: '技能名称', level: '熟练程度' },
    projects: {
        name: '项目名称', description: '项目描述', url: '项目链接',
        technologies: '使用技术'
    },
    languages: { name: '语言名称', proficiency: '熟练程度' },
    certifications: { name: '证书名称', issuer: '颁发机构', date: '获得日期' }
};

// ===== 初始化 =====
let resumeData = INITIAL_DATA;

document.addEventListener('DOMContentLoaded', () => {
    // 填充表单初始值
    populateForm(resumeData);
    // 渲染所有数组项
    renderAllArrays();
});

/**
 * 填充简单字段（非数组）
 */
function populateForm(data) {
    document.querySelectorAll('[data-path]').forEach(input => {
        const path = input.getAttribute('data-path');
        const value = getNestedValue(data, path);
        if (value !== undefined && value !== null) {
            input.value = value;
        }
    });
}

/**
 * 渲染所有数组列表
 */
function renderAllArrays() {
    renderArray('work_experience', WORK_EXPERIENCE_TEMPLATE);
    renderArray('education', EDUCATION_TEMPLATE);
    renderArray('skills', SKILL_TEMPLATE);
    renderArray('projects', PROJECT_TEMPLATE);
    renderArray('languages', LANGUAGE_TEMPLATE);
    renderArray('certifications', CERTIFICATION_TEMPLATE);
}

/**
 * 渲染单个数组区域
 */
function renderArray(key, template) {
    const container = document.getElementById(key + '-list');
    if (!container) return;
    container.innerHTML = '';

    const items = resumeData[key] || [];
    items.forEach((item, index) => {
        container.appendChild(createArrayItemElement(key, item, index, template));
    });
}

/**
 * 创建单个数组项的 DOM 元素
 */
function createArrayItemElement(key, item, index, template) {
    const div = document.createElement('div');
    div.className = 'array-item';

    const labels = FIELD_LABELS[key] || {};

    let html = `<div class="array-item-header">
        <span class="item-index">#${index + 1}</span>
        <button type="button" class="btn btn-danger" onclick="removeArrayItem('${key}', ${index})">删除</button>
    </div><div class="form-grid">`;

    for (const [field, defaultValue] of Object.entries(template)) {
        if (Array.isArray(defaultValue)) {
            // 子数组（如 highlights, technologies）
            html += `<div class="form-group" style="grid-column: 1 / -1;">
                <label>${labels[field] || field}</label>
                <div class="highlight-sub-list" data-key="${key}" data-index="${index}" data-field="${field}">`;
            const subItems = item[field] || [''];
            subItems.forEach((subVal, si) => {
                html += `<div class="form-group" style="flex-direction: row; gap: 8px; align-items: center;">
                    <input type="text" value="${escapeHtml(subVal)}"
                           data-array-key="${key}" data-array-index="${index}"
                           data-array-field="${field}" data-sub-index="${si}"
                           style="flex: 1;" placeholder="${labels[field] || field}">
                    <button type="button" class="btn btn-danger"
                            onclick="removeSubItem(this, '${key}', ${index}, '${field}', ${si})"
                            style="flex-shrink: 0;">×</button>
                </div>`;
            });
            html += `<button type="button" class="btn btn-add"
                        onclick="addSubItem(this, '${key}', ${index}, '${field}')"
                        style="margin-top: 4px;">+ 添加</button>
                </div></div>`;
        } else {
            const value = item[field] !== undefined ? item[field] : defaultValue;
            const isDate = field.includes('date');
            html += `<div class="form-group">
                <label>${labels[field] || field}</label>
                <input type="${isDate ? 'month' : 'text'}"
                       value="${escapeHtml(String(value))}"
                       data-array-key="${key}" data-array-index="${index}"
                       data-array-field="${field}"
                       placeholder="${labels[field] || field}">
            </div>`;
        }
    }
    html += '</div>';
    div.innerHTML = html;
    return div;
}

/**
 * 添加数组项
 */
function addArrayItem(key, template) {
    if (!resumeData[key]) resumeData[key] = [];
    // 深拷贝模板
    const newItem = JSON.parse(JSON.stringify(template));
    resumeData[key].push(newItem);
    renderArray(key, template);
}

/**
 * 删除数组项
 */
function removeArrayItem(key, index) {
    if (!confirm('确定要删除这一项吗？')) return;
    resumeData[key].splice(index, 1);
    renderArray(key, getTemplateForKey(key));
}

/**
 * 添加子数组项（highlights, technologies）
 */
function addSubItem(btn, key, index, field) {
    resumeData[key][index][field].push('');
    renderArray(key, getTemplateForKey(key));
}

/**
 * 删除子数组项
 */
function removeSubItem(btn, key, index, field, subIndex) {
    resumeData[key][index][field].splice(subIndex, 1);
    renderArray(key, getTemplateForKey(key));
}

/**
 * 从 DOM 收集所有表单数据到 resumeData
 */
function collectFormData() {
    // 收集顶层字段
    document.querySelectorAll('[data-path]').forEach(input => {
        setNestedValue(resumeData, input.getAttribute('data-path'), input.value);
    });

    // 收集数组字段
    document.querySelectorAll('[data-array-key]').forEach(input => {
        const key = input.getAttribute('data-array-key');
        const index = parseInt(input.getAttribute('data-array-index'));
        const field = input.getAttribute('data-array-field');
        const subIndex = input.getAttribute('data-sub-index');

        if (!resumeData[key]) resumeData[key] = [];
        if (!resumeData[key][index]) return;

        if (subIndex !== null && subIndex !== undefined) {
            // 子数组字段
            if (!resumeData[key][index][field]) resumeData[key][index][field] = [];
            resumeData[key][index][field][parseInt(subIndex)] = input.value;
        } else {
            // 普通数组字段
            resumeData[key][index][field] = input.value;
        }
    });
}

/**
 * 保存所有数据
 */
async function saveAll() {
    collectFormData();

    const msgEl = document.getElementById('save-message');
    msgEl.style.display = 'block';
    msgEl.className = 'save-message';
    msgEl.textContent = '保存中...';

    try {
        const resp = await fetch('/admin/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(resumeData)
        });
        const result = await resp.json();
        if (result.success) {
            msgEl.className = 'save-message success';
            msgEl.textContent = '✓ ' + result.message;
        } else {
            msgEl.className = 'save-message error';
            msgEl.textContent = '✗ ' + result.message;
        }
    } catch (err) {
        msgEl.className = 'save-message error';
        msgEl.textContent = '✗ 网络错误，请重试';
    }

    // 3秒后自动隐藏消息
    setTimeout(() => { msgEl.style.display = 'none'; }, 3000);
}

// ===== 工具函数 =====
function getTemplateForKey(key) {
    const map = {
        work_experience: WORK_EXPERIENCE_TEMPLATE,
        education: EDUCATION_TEMPLATE,
        skills: SKILL_TEMPLATE,
        projects: PROJECT_TEMPLATE,
        languages: LANGUAGE_TEMPLATE,
        certifications: CERTIFICATION_TEMPLATE
    };
    return map[key] || {};
}

function getNestedValue(obj, path) {
    return path.split('.').reduce((o, k) => (o && o[k] !== undefined) ? o[k] : '', obj);
}

function setNestedValue(obj, path, value) {
    const keys = path.split('.');
    const last = keys.pop();
    const target = keys.reduce((o, k) => {
        if (!o[k]) o[k] = {};
        return o[k];
    }, obj);
    target[last] = value;
}


