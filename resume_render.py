"""Генерация HTML-резюме (с защитой от инъекций) и конвертация в PDF.

Безопасность: ВСЕ пользовательские значения проходят через html.escape, переносы
строк превращаются в <br> уже ПОСЛЕ экранирования — вставить теги/скрипт нельзя.
"""
from __future__ import annotations

import html
import logging

log = logging.getLogger(__name__)


def _safe(value: str) -> str:
    """Экранирует текст и сохраняет переносы строк как <br>."""
    return html.escape(value or "").replace("\n", "<br>")


def _skills_chips(skills: str) -> str:
    items = [s.strip() for s in (skills or "").replace(";", ",").split(",") if s.strip()]
    return "".join(f"<span class='chip'>{html.escape(s)}</span>" for s in items)


def build_html(data: dict) -> str:
    name = _safe(data.get("fullname", "Имя Фамилия"))
    position = _safe(data.get("position", "Должность"))
    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Резюме — {name}</title>
<style>
  :root {{ --accent:#2563eb; --ink:#0f172a; --muted:#475569; --line:#e2e8f0; }}
  * {{ box-sizing:border-box; }}
  body {{ font-family:-apple-system,"Segoe UI",Roboto,Arial,sans-serif; color:var(--ink);
         margin:0; background:#f1f5f9; line-height:1.6; }}
  .page {{ max-width:760px; margin:32px auto; background:#fff; border-radius:14px; overflow:hidden;
           box-shadow:0 10px 40px rgba(15,23,42,.1); }}
  .header {{ background:linear-gradient(135deg,var(--accent),#1e3a8a); color:#fff; padding:40px; }}
  .header h1 {{ margin:0; font-size:32px; }}
  .header p {{ margin:6px 0 0; opacity:.9; font-size:18px; }}
  .body {{ padding:32px 40px 40px; }}
  section {{ margin-bottom:26px; }}
  h2 {{ font-size:14px; text-transform:uppercase; letter-spacing:.08em; color:var(--accent);
        border-bottom:2px solid var(--line); padding-bottom:6px; margin:0 0 12px; }}
  .text {{ color:var(--muted); }}
  .chip {{ display:inline-block; background:#eff6ff; color:#1e40af; border:1px solid #dbeafe;
           padding:5px 12px; border-radius:999px; font-size:14px; margin:0 6px 6px 0; }}
  @media print {{ body {{ background:#fff; }} .page {{ box-shadow:none; margin:0; border-radius:0; }} }}
</style></head>
<body><div class="page">
  <div class="header"><h1>{name}</h1><p>{position}</p></div>
  <div class="body">
    <section><h2>Опыт работы</h2><div class="text">{_safe(data.get('experience','—'))}</div></section>
    <section><h2>Навыки</h2><div>{_skills_chips(data.get('skills',''))}</div></section>
    <section><h2>Образование</h2><div class="text">{_safe(data.get('education','—'))}</div></section>
    <section><h2>Контакты</h2><div class="text">{_safe(data.get('contacts','—'))}</div></section>
  </div>
</div></body></html>"""


def build_pdf(html_str: str) -> bytes | None:
    """Возвращает PDF-байты через WeasyPrint или None, если библиотека/системные
    зависимости недоступны (тогда бот отдаст HTML)."""
    try:
        from weasyprint import HTML
    except Exception as e:  # noqa: BLE001 — нет системных libs (pango/cairo) и т.п.
        log.warning("WeasyPrint недоступен, PDF пропущен: %s", e)
        return None
    try:
        return HTML(string=html_str).write_pdf()
    except Exception as e:  # noqa: BLE001
        log.error("Ошибка генерации PDF: %s", e)
        return None
