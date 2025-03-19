from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from bot.keyboards.inline import style_picker_kb

router = Router()

INTRO = """
<b>CALLSIGN GENERATION SYSTEM</b>
<i>Integrated with Paranormal Registry</i>

I generate operation callsigns and cross-reference them \
against the Bureau's paranormal incident database.

If your callsign already appears in known event records — \
you're already on their radar.

<b>Commands:</b>
  /callsign — generate a callsign with style picker
  /check &lt;name&gt; — run FBI check on any designation
  /styles — view available generation styles
  /status — check API connectivity
  /help — this message
"""

HELP = """
<b>COMMAND REFERENCE</b>

<code>/callsign</code>
  Generate a callsign. Choose style, language, word count.

<code>/callsign military</code>
  Skip the picker — generate directly with a style.
  Available: military · nature · abstract · cosmic

<code>/check IRON FALCON</code>
  Check if a name appears in the paranormal registry.
  Case-insensitive. Multi-word works.

<code>/styles</code>
  See all styles with examples.

<code>/status</code>
  Health check both APIs.
"""


@router.message(Command("start"))
async def cmd_start(msg: Message):
    await msg.answer(
        INTRO.strip(),
        parse_mode="HTML",
        reply_markup=style_picker_kb(),
    )


@router.message(Command("help"))
async def cmd_help(msg: Message):
    await msg.answer(HELP.strip(), parse_mode="HTML")
