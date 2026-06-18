"""Сбор роутеров."""
from aiogram import Router

from . import resume


def get_routers() -> list[Router]:
    return [resume.router]
