import asyncio

import aiohttp
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.config import settings
from bot.keyboards.inline import styles_kb
from bot.services.codename import STYLE_LABELS

router = Router()

STYLE_EXAMPLES = {
    "military": "IRON FALCON · SILENT COBRA · GHOST TITAN",
    "nature":   "AMBER FOX · DRIFT OAK · STORM LYNX",
    "abstract": "VOID SIGNAL · NULL ECHO · PRIME DELTA",
    "cosmic":   "DARK NEBULA · BINARY PULSE · SOLAR RIFT",
}


async def _ping(url: str, path: str = "/health") -> tuple[bool, str]:
    try:
        async with aiohttp.ClientSession() as s:
            async with s.get(url + path, timeout=aiohttp.ClientTimeout(total=4)) as r:
                return r.status == 200, str(r.status)
    except Exception as e:
        return False, str(e)[:60]


@router.message(Command("status"))
async def cmd_status(msg: Message):
    thinking = await msg.answer("🔌 Checking connections…")

    (cn_ok, cn_status), (ha_ok, ha_status) = await asyncio.gather(
        _ping(settings.codename_api_url),
        _ping(settings.haunted_api_url),
    )

    lines = [
        "<b>SYSTEM STATUS</b>",
        "",
        f"{'🟢' if cn_ok else '🔴'} <b>codename-generator</b>",
        f"  <code>{settings.codename_api_url}</code>  ·  {cn_status}",
        "",
        f"{'🟢' if ha_ok else '🔴'} <b>haunted-api</b>",
        f"  <code>{settings.haunted_api_url}</code>  ·  {ha_status}",
        "",
    ]

    if cn_ok and ha_ok:
        lines.append("All systems operational. Ready for deployment.")
    elif not cn_ok and not ha_ok:
        lines.append("⚠️ Both APIs offline. Run them locally or via Docker Compose.")
    else:
        offline = "codename-generator" if not cn_ok else "haunted-api"
        lines.append(f"⚠️  <code>{offline}</code> is offline.")

    await thinking.edit_text("\n".join(lines), parse_mode="HTML")


@router.message(Command("styles"))
async def cmd_styles(msg: Message):
    lines = ["<b>GENERATION STYLES</b>", ""]
    for style, label in STYLE_LABELS.items():
        examples = STYLE_EXAMPLES.get(style, "")
        lines += [
            f"{label}",
            f"  <i>{examples}</i>",
            "",
        ]
    lines.append("Pick a style to generate:")
    await msg.answer(
        "\n".join(lines),
        parse_mode="HTML",
        reply_markup=styles_kb(),
    )
