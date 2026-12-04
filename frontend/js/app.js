// ВАЖНО: после деплоя бэкенда на Render замените этот адрес
const API_URL = 'https://my-diary-api-ynmx.onrender.com';

// ---------- Вспомогательные ----------
function showMessage(elId, msg, isError = true) {
    const el = document.getElementById(elId);
    if (!el) return;
    el.textContent = msg;
    el.className = isError ? 'error' : 'success';
}

async function fetchJSON(url, options = {}) {
    const res = await fetch(url, options);
    if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.error || `Ошибка ${res.status}`);
    }
    return res.json();
}

// ---------- index.html: список учеников ----------
async function loadStudents() {
    const tbody = document.querySelector('#students-table tbody');
    if (!tbody) return;
    try {
        const students = await fetchJSON(`${API_URL}/api/students`);
        tbody.innerHTML = students.map(s => `
            <tr>
                <td>${s.id}</td>
                <td>${s.full_name}</td>
                <td>${s.class_name}</td>
                <td><a class="btn" href="grades.html?student_id=${s.id}">Оценки</a></td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="4" class="error">Не удалось загрузить: ${e.message}</td></tr>`;
    }
}

// ---------- grades.html: CRUD оценок ----------
let studentsCache = [];

async function loadStudentsForSelect() {
    const select = document.getElementById('student-select');
    if (!select) return;
    try {
        studentsCache = await fetchJSON(`${API_URL}/api/students`);
        select.innerHTML = studentsCache.map(s =>
            `<option value="${s.id}">${s.full_name} (${s.class_name})</option>`
        ).join('');
    } catch (e) {
        showMessage('form-msg', 'Не удалось загрузить учеников: ' + e.message);
    }
}

async function loadGrades() {
    const tbody = document.querySelector('#grades-table tbody');
    if (!tbody) return;
    try {
        const url = new URL(`${API_URL}/api/grades`);
        const params = new URLSearchParams(window.location.search);
        if (params.get('student_id')) {
            url.searchParams.set('student_id', params.get('student_id'));
        }
        const grades = await fetchJSON(url);
        tbody.innerHTML = grades.map(g => `
            <tr>
                <td>${g.id}</td>
                <td>${g.student_name || g.student_id}</td>
                <td>${g.subject}</td>
                <td>${g.value}</td>
                <td>${g.date}</td>
                <td>
                    <button onclick="editGrade(${g.id})">Ред.</button>
                    <button class="btn-danger" onclick="deleteGrade(${g.id})">Удал.</button>
                </td>
            </tr>
        `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" class="error">${e.message}</td></tr>`;
    }
}

async function createGrade(e) {
    e.preventDefault();
    const subject = document.getElementById('subject').value.trim();
    const value = parseInt(document.getElementById('value').value, 10);
    const date = document.getElementById('date').value;
    const student_id = parseInt(document.getElementById('student-select').value, 10);

    if (!subject || !date || !student_id) {
        showMessage('form-msg', 'Заполните все поля');
        return;
    }
    if (isNaN(value) || value < 1 || value > 5) {
        showMessage('form-msg', 'Оценка должна быть от 1 до 5');
        return;
    }

    try {
        await fetchJSON(`${API_URL}/api/grades`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subject, value, date, student_id })
        });
        showMessage('form-msg', 'Оценка добавлена', false);
        document.getElementById('grade-form').reset();
        loadGrades();
    } catch (e) {
        showMessage('form-msg', e.message);
    }
}

async function deleteGrade(id) {
    if (!confirm('Удалить оценку?')) return;
    try {
        await fetchJSON(`${API_URL}/api/grades/${id}`, { method: 'DELETE' });
        loadGrades();
    } catch (e) {
        alert(e.message);
    }
}

async function editGrade(id) {
    const newSubject = prompt('Новый предмет:');
    if (newSubject === null) return;
    const newValue = prompt('Новая оценка (1–5):');
    if (newValue === null) return;
    const val = parseInt(newValue, 10);
    if (isNaN(val) || val < 1 || val > 5) {
        alert('Оценка должна быть от 1 до 5');
        return;
    }
    try {
        await fetchJSON(`${API_URL}/api/grades/${id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ subject: newSubject.trim(), value: val })
        });
        loadGrades();
    } catch (e) {
        alert(e.message);
    }
}

// ---------- Инициализация страницы ----------
document.addEventListener('DOMContentLoaded', () => {
    loadStudents();
    loadStudentsForSelect();
    loadGrades();

    const form = document.getElementById('grade-form');
    if (form) form.addEventListener('submit', createGrade);
});