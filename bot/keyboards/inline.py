from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from bot.services.codename import STYLE_LABELS


def style_picker_kb() -> InlineKeyboardMarkup:
    """Style selection keyboard for /callsign."""
    builder = InlineKeyboardBuilder()
    for style, label in STYLE_LABELS.items():
        builder.button(text=label, callback_data=f"gen:{style}:en:2")
    builder.adjust(2)
    return builder.as_markup()


def language_kb(style: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🇬🇧 English", callback_data=f"gen:{style}:en:2")
    builder.button(text="🇷🇺 Русский", callback_data=f"gen:{style}:ru:2")
    builder.adjust(2)
    return builder.as_markup()


def wordcount_kb(style: str, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="1 word",  callback_data=f"gen:{style}:{lang}:1")
    builder.button(text="2 words", callback_data=f"gen:{style}:{lang}:2")
    builder.button(text="3 words", callback_data=f"gen:{style}:{lang}:3")
    builder.adjust(3)
    return builder.as_markup()


def after_generate_kb(callsign_value: str, codename_id: int) -> InlineKeyboardMarkup:
    """Shown after a dossier is generated."""
    builder = InlineKeyboardBuilder()
    builder.button(text="🔄 New callsign",   callback_data="new_callsign")
    builder.button(text="🔁 Same style",     callback_data="regen_same")
    builder.button(text="📋 Copy callsign",  callback_data=f"copy:{callsign_value}")
    builder.adjust(2, 1)
    return builder.as_markup()


def styles_kb() -> InlineKeyboardMarkup:
    """Quick style buttons for style info."""
    builder = InlineKeyboardBuilder()
    for style in STYLE_LABELS:
        builder.button(text=f"Try {style}", callback_data=f"gen:{style}:en:2")
    builder.adjust(2)
    return builder.as_markup()
