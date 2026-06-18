"""Описание полей резюме — единый источник для FSM, /edit и шаблона."""
from aiogram.fsm.state import State, StatesGroup


class ResumeForm(StatesGroup):
    fullname = State()
    position = State()
    experience = State()
    skills = State()
    education = State()
    contacts = State()


# Порядок и подписи полей. key совпадает с именем состояния и ключом в БД.
FIELDS: list[dict] = [
    {"key": "fullname", "state": ResumeForm.fullname, "label": "ФИО",
     "prompt": "Шаг 1/6. Введите ваше <b>ФИО</b>:", "multiline": False},
    {"key": "position", "state": ResumeForm.position, "label": "Должность",
     "prompt": "Шаг 2/6. Какую <b>должность</b> вы ищете? (напр. Backend-разработчик)", "multiline": False},
    {"key": "experience", "state": ResumeForm.experience, "label": "Опыт работы",
     "prompt": "Шаг 3/6. Опишите <b>опыт работы</b> (компании, роли, годы — можно несколькими строками):",
     "multiline": True},
    {"key": "skills", "state": ResumeForm.skills, "label": "Навыки",
     "prompt": "Шаг 4/6. Перечислите <b>навыки</b> через запятую (напр. Python, SQL, Docker):",
     "multiline": False},
    {"key": "education", "state": ResumeForm.education, "label": "Образование",
     "prompt": "Шаг 5/6. Укажите <b>образование</b> (вуз, специальность, год):", "multiline": True},
    {"key": "contacts", "state": ResumeForm.contacts, "label": "Контакты",
     "prompt": "Шаг 6/6. Ваши <b>контакты</b> (email, телефон, Telegram):", "multiline": True},
]

FIELD_BY_KEY = {f["key"]: f for f in FIELDS}
