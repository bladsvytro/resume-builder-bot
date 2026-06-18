"""Конструктор резюме: пошаговый сбор, редактирование, выгрузка HTML/PDF."""
import logging

from aiogram import Router, F
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from config import Config
from database import Database
from fields import FIELDS, FIELD_BY_KEY, ResumeForm
from keyboards import start_kb, result_kb, edit_kb, REMOVE
from resume_render import build_html, build_pdf

log = logging.getLogger(__name__)
router = Router(name="resume")

STATE_TO_KEY = {f["state"].state: f["key"] for f in FIELDS}
ALL_STATES = [f["state"] for f in FIELDS]


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "Я соберу для вас аккуратное <b>резюме</b> за 6 шагов и пришлю готовый файл "
        "(HTML + PDF). В конце можно отредактировать любой пункт.\n\n"
        "Команды: /new — создать, /edit — изменить, /download_pdf — выгрузить PDF.",
        reply_markup=start_kb(),
    )


@router.message(Command("new"))
@router.message(F.text == "📝 Создать резюме")
@router.message(F.text == "🔁 Заново")
async def begin(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    await state.update_data(data={}, editing=False)
    first = FIELDS[0]
    await state.set_state(first["state"])
    await message.answer(first["prompt"], reply_markup=REMOVE)


@router.message(StateFilter(*ALL_STATES), F.text)
async def collect(message: Message, state: FSMContext, db: Database) -> None:
    cur = await state.get_state()
    key = STATE_TO_KEY[cur]
    fsm = await state.get_data()
    data = fsm.get("data", {})
    data[key] = message.text.strip()
    await state.update_data(data=data)

    if fsm.get("editing"):
        await state.clear()
        await db.save(message.from_user.id, data)
        await message.answer(f"✅ Поле «{FIELD_BY_KEY[key]['label']}» обновлено.")
        await _send_resume(message, data)
        return

    # следующий шаг или финал
    idx = next(i for i, f in enumerate(FIELDS) if f["key"] == key)
    if idx + 1 < len(FIELDS):
        nxt = FIELDS[idx + 1]
        await state.set_state(nxt["state"])
        await message.answer(nxt["prompt"])
    else:
        await state.clear()
        await db.save(message.from_user.id, data)
        await message.answer("🎉 Резюме готово!")
        await _send_resume(message, data)


async def _send_resume(message: Message, data: dict) -> None:
    html_str = build_html(data)
    safe_name = (data.get("fullname") or "resume").replace(" ", "_")
    await message.answer_document(
        BufferedInputFile(html_str.encode("utf-8"), filename=f"{safe_name}.html"),
        caption="Ваше резюме (HTML — откроется в браузере). Кнопкой ниже можно скачать PDF.",
        reply_markup=result_kb(),
    )


@router.message(Command("download_pdf"))
@router.message(F.text == "📄 Скачать PDF")
async def download_pdf(message: Message, db: Database) -> None:
    data = await db.get(message.from_user.id)
    if not data:
        await message.answer("Сначала создайте резюме: /new", reply_markup=start_kb())
        return
    html_str = build_html(data)
    pdf = build_pdf(html_str)
    safe_name = (data.get("fullname") or "resume").replace(" ", "_")
    if pdf:
        await message.answer_document(
            BufferedInputFile(pdf, filename=f"{safe_name}.pdf"),
            caption="Ваше резюме в PDF 📄", reply_markup=result_kb(),
        )
    else:
        await message.answer_document(
            BufferedInputFile(html_str.encode("utf-8"), filename=f"{safe_name}.html"),
            caption="PDF-движок не настроен на сервере — вот HTML-версия "
                    "(открой в браузере → «Печать» → «Сохранить как PDF»).",
            reply_markup=result_kb(),
        )


@router.message(Command("edit"))
@router.message(F.text == "✏️ Изменить")
async def edit_menu(message: Message, db: Database) -> None:
    data = await db.get(message.from_user.id)
    if not data:
        await message.answer("Сначала создайте резюме: /new", reply_markup=start_kb())
        return
    await message.answer("Что изменить?", reply_markup=edit_kb())


@router.callback_query(F.data.startswith("edit:"))
async def edit_field(call: CallbackQuery, state: FSMContext, db: Database) -> None:
    key = call.data.split(":", 1)[1]
    field = FIELD_BY_KEY.get(key)
    if not field:
        await call.answer()
        return
    data = await db.get(call.from_user.id)
    await state.update_data(data=data, editing=True)
    await state.set_state(field["state"])
    await call.message.answer(f"Введите новое значение для «{field['label']}»:")
    await call.answer()
