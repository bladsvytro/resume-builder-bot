# 📄 resume-builder-bot — Telegram-бот конструктор резюме

Бот на **aiogram 3.x** (Python 3.12+): по шагам собирает данные (ФИО, должность,
опыт, навыки, образование, контакты), генерирует аккуратное **HTML-резюme** и
**PDF** (WeasyPrint). Данные хранятся в **SQLite** по `user_id`, любой пункт можно
отредактировать.

## ✨ Возможности
- 📝 Пошаговый сбор резюме (FSM, 6 полей), команды `/new`, `/edit`, `/download_pdf`.
- 🎨 Красивый HTML-шаблон с встроенным CSS (градиентная шапка, чипы навыков, печать в PDF).
- 🛡 **Безопасность**: все поля проходят `html.escape` — вставить теги/скрипт в резюме нельзя
  (есть тест на XSS). Переносы строк сохраняются как `<br>` уже после экранирования.
- 🗄 SQLite по `user_id` — резюме сохраняется между сессиями, доступно редактирование.
- 📎 Отправка результата **файлом** (`.html`/`.pdf`) — корректно для «больших» резюме (не упираемся в лимит длины сообщения).
- ♻️ PDF опционален: если WeasyPrint/сис-библиотеки недоступны — бот отдаёт HTML с подсказкой «Печать → Сохранить как PDF».

## 📁 Структура
```
resume-builder-bot/
├── bot.py             # вход: БД + polling
├── config.py          # BOT_TOKEN, DB_PATH
├── fields.py          # поля резюме + FSM-состояния (единый источник)
├── database.py        # aiosqlite: резюме по user_id (поля в JSON)
├── resume_render.py   # build_html (с экранированием) + build_pdf (WeasyPrint)
├── keyboards.py       # клавиатуры: старт, результат, меню редактирования
├── handlers/resume.py
├── requirements.txt · .env.example · Dockerfile · Procfile
```

## 🚀 Локальный запуск (Python 3.12+)
```powershell
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # впишите BOT_TOKEN
python bot.py
```
> Если WeasyPrint не ставится на Windows — это нормально: бот будет отдавать HTML
> (PDF проще генерировать на сервере в Docker, где доступны системные библиотеки).

## 🖨 PDF и WeasyPrint
В 2025 для HTML→PDF из Python наиболее простой путь без headless-браузера — **WeasyPrint**
(чистый Python + системные библиотеки рендеринга, без Selenium/wkhtmltopdf). Нужны пакеты
**pango / cairo / gdk-pixbuf** — они уже прописаны в `Dockerfile`:
```
libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf-2.0-0 libcairo2 libffi-dev
```

## ☁️ Где развернуть — сравнение

| | PythonAnywhere (free) | Railway.app (hobby) |
|---|---|---|
| Запуск long-polling воркера | ⚠️ не для постоянных процессов (free) — лучше «Always-on task», есть на платном | ✅ из коробки (`Procfile worker`) |
| Системные libs для WeasyPrint | устанавливаются, но ограниченно | ✅ через Docker (`Dockerfile`) — полный контроль |
| Постоянное хранилище SQLite | ✅ файловая система постоянна | ✅ через Volume на `/data` |
| Простота | проще для новичка | чуть сложнее, но гибче |

**Вывод:** для бота с PDF удобнее **Railway** (Docker + volume).
PythonAnywhere подойдёт для версии без PDF (только HTML) на «Always-on task».

### Railway (рекомендуется)
1. Запушьте репозиторий на GitHub.
2. railway.app → **New Project → Deploy from GitHub repo**.
3. Railway соберёт по `Dockerfile` (с системными libs для PDF).
4. **Variables**: `BOT_TOKEN`, `DB_PATH=/data/resumes.db`; подключите **Volume** на `/data`.
5. Deploy — бот стартует как воркер.

## 🔧 Git
`.gitignore` уже исключает `*.pyc`, `*.db`, `.env`, `.venv/`.
```powershell
git init && git add . && git commit -m "Initial commit: бот-конструктор резюме"
git branch -M main
git remote add origin https://github.com/bladsvytro/resume-builder-bot.git
git push -u origin main
```

## 📄 Лицензия
MIT — см. [LICENSE](LICENSE).
