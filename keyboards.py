"""Клавиатуры конструктора резюме."""
from aiogram.types import ReplyKeyboardMarkup, InlineKeyboardMarkup, ReplyKeyboardRemove
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder

from fields import FIELDS


def start_kb() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="📝 Создать резюме")
    return kb.as_markup(resize_keyboard=True)


def result_kb() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardBuilder()
    kb.button(text="📄 Скачать PDF")
    kb.button(text="✏️ Изменить")
    kb.button(text="🔁 Заново")
    kb.adjust(2, 1)
    return kb.as_markup(resize_keyboard=True)


def edit_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for f in FIELDS:
        kb.button(text=f["label"], callback_data=f"edit:{f['key']}")
    kb.adjust(2)
    return kb.as_markup()


REMOVE = ReplyKeyboardRemove()
