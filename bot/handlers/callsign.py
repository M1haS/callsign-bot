import asyncio
import logging
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from bot.services.codename import generate_callsign, CodenameAPIError, STYLE_LABELS
from bot.services.haunted import fbi_check, HauntedAPIError
from bot.services.dossier import build_dossier, build_check_only
from bot.keyboards.inline import style_picker_kb, after_generate_kb

router = Router()
log = logging.getLogger(__name__)

# stores last used style per user for "regen same" button
_last_style: dict[int, tuple[str, str, int]] = {}  # user_id → (style, lang, words)


async def _generate_and_check(
    style: str, lang: str, words: int, user_id: int
) -> tuple[str, object, object]:
    """Run codename generation and FBI check concurrently."""
    callsign = await generate_callsign(style=style, language=lang, word_count=words)
    fbi = await fbi_check(callsign.value)
    _last_style[user_id] = (style, lang, words)
    return build_dossier(callsign, fbi), callsign, fbi


@router.message(Command("callsign"))
async def cmd_callsign(msg: Message):
    args = msg.text.split(maxsplit=1)
    if len(args) > 1:
        style_arg = args[1].strip().lower()
        if style_arg not in STYLE_LABELS:
            await msg.answer(
                f"Unknown style <code>{style_arg}</code>.\n"
                f"Available: {', '.join(STYLE_LABELS.keys())}",
                parse_mode="HTML",
            )
            return
        # Direct generation
        thinking = await msg.answer("🔍 Generating and running bureau check…")
        try:
            text, callsign, _ = await _generate_and_check(
                style_arg, "en", 2, msg.from_user.id
            )
            await thinking.edit_text(
                text,
                parse_mode="HTML",
                reply_markup=after_generate_kb(callsign.value, callsign.codename_id),
            )
        except (CodenameAPIError, HauntedAPIError) as e:
            await thinking.edit_text(f"❌ {e}")
    else:
        await msg.answer(
            "Choose a generation style:",
            reply_markup=style_picker_kb(),
        )


@router.callback_query(F.data.startswith("gen:"))
async def cb_generate(query: CallbackQuery):
    _, style, lang, words_str = query.data.split(":")
    words = int(words_str)

    await query.answer("⚙️ Generating…")
    await query.message.edit_text("🔍 Running bureau check, stand by…")

    try:
        text, callsign, _ = await _generate_and_check(
            style, lang, words, query.from_user.id
        )
        await query.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=after_generate_kb(callsign.value, callsign.codename_id),
        )
    except CodenameAPIError as e:
        await query.message.edit_text(
            f"❌ Codename API error: {e}\n\nMake sure codename-generator is running."
        )
    except HauntedAPIError as e:
        await query.message.edit_text(
            f"⚠️ Bureau database unreachable: {e}\n\n"
            "Codename generated but cross-reference skipped."
        )
    except Exception as e:
        log.exception("Unexpected error in cb_generate")
        await query.message.edit_text(f"❌ Unexpected error: {e}")


@router.callback_query(F.data == "new_callsign")
async def cb_new_callsign(query: CallbackQuery):
    await query.answer()
    await query.message.edit_text(
        "Choose a generation style:",
        reply_markup=style_picker_kb(),
    )


@router.callback_query(F.data == "regen_same")
async def cb_regen_same(query: CallbackQuery):
    user_id = query.from_user.id
    style, lang, words = _last_style.get(user_id, ("military", "en", 2))
    await query.answer("⚙️ Regenerating…")
    await query.message.edit_text("🔍 Running bureau check…")
    try:
        text, callsign, _ = await _generate_and_check(style, lang, words, user_id)
        await query.message.edit_text(
            text,
            parse_mode="HTML",
            reply_markup=after_generate_kb(callsign.value, callsign.codename_id),
        )
    except (CodenameAPIError, HauntedAPIError) as e:
        await query.message.edit_text(f"❌ {e}")


@router.callback_query(F.data.startswith("copy:"))
async def cb_copy(query: CallbackQuery):
    name = query.data.split(":", 1)[1]
    await query.answer(f"Callsign: {name}", show_alert=True)


@router.message(Command("check"))
async def cmd_check(msg: Message):
    args = msg.text.split(maxsplit=1)
    if len(args) < 2 or not args[1].strip():
        await msg.answer(
            "Usage: <code>/check IRON FALCON</code>\n"
            "Provide the designation to search in the registry.",
            parse_mode="HTML",
        )
        return

    name = args[1].strip()
    thinking = await msg.answer(f"🔍 Checking <code>{name.upper()}</code> in bureau records…", parse_mode="HTML")

    try:
        fbi = await fbi_check(name)
        text = build_check_only(name, fbi)
        await thinking.edit_text(text, parse_mode="HTML")
    except HauntedAPIError as e:
        await thinking.edit_text(f"❌ Bureau database unreachable: {e}")
    except Exception as e:
        log.exception("Unexpected error in cmd_check")
        await thinking.edit_text(f"❌ {e}")
