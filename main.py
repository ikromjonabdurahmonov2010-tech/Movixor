import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

BOT_TOKEN = "8344603285:AAEmV_4Bm7UoYCfcvlWTvAhVUlxXgoYdQ7s"
ADMIN_ID = 8010711230  # <-- bu yerga admin id yozing
CHANNEL_ID = "@HelpITUZ"  # <-- majburiy obuna kanali

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

movies = {}   # {kod: {"file_id":..., "caption":...}}
users = set() # start bosgan userlar

# =========================
# Holatlar
# =========================
class AddMovie(StatesGroup):
    waiting_video = State()
    waiting_code = State()

class SendMessage(StatesGroup):
    waiting_text = State()

class SearchMovie(StatesGroup):
    waiting_code = State()

# =========================
# Keyboard
# =========================
def get_keyboard(user_id):
    buttons = [
        [KeyboardButton(text="🔍 Kino qidirish")]
    ]
    if user_id == ADMIN_ID:
        buttons.append([KeyboardButton(text="➕ Kino qo'shish")])
        buttons.append([KeyboardButton(text="📢 Habar yuborish")])

    return ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True
    )

# =========================
# Start + majburiy obuna tekshirish
# =========================
@dp.message(CommandStart())
async def start_handler(message: Message):
    try:
        member = await bot.get_chat_member(CHANNEL_ID, message.from_user.id)
        if member.status == "left":
            await message.answer(f"❌ Kanalga obuna bo‘ling: {CHANNEL_ID}")
            return
    except:
        await message.answer("❌ Kanalni topib bo‘lmadi yoki xato username")
        return

    users.add(message.from_user.id)
    await message.answer("Xush kelibsiz 🎬", reply_markup=get_keyboard(message.from_user.id))

# =========================
# Kino qo'shish (Admin)
# =========================
@dp.message(F.text == "➕ Kino qo'shish")
async def add_movie_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("🎬 Video faylni yuboring (mp4 yoki telegram video) va captionga kino nomini yozing:")
    await state.set_state(AddMovie.waiting_video)

@dp.message(AddMovie.waiting_video, F.video)
async def get_movie_video(message: Message, state: FSMContext):
    file_id = message.video.file_id
    caption = message.caption if message.caption else "🎬 Kino"  # caption bo'lmasa default
    await state.update_data(file_id=file_id, caption=caption)
    await message.answer("🔢 Kino kodini kiriting:")
    await state.set_state(AddMovie.waiting_code)

@dp.message(AddMovie.waiting_code)
async def get_movie_code(message: Message, state: FSMContext):
    data = await state.get_data()
    file_id = data["file_id"]
    caption = data["caption"]
    code = message.text

    movies[code] = {"file_id": file_id, "caption": caption}
    await message.answer("✅ Kino qo'shildi!")
    await state.clear()

# =========================
# Kino qidirish
# =========================
@dp.message(F.text == "🔍 Kino qidirish")
async def search_movie_start(message: Message, state: FSMContext):
    await message.answer("🔎 Kino kodini kiriting:")
    await state.set_state(SearchMovie.waiting_code)

@dp.message(SearchMovie.waiting_code)
async def search_movie(message: Message, state: FSMContext):
    code = message.text

    if code in movies:
        movie = movies[code]
        await message.answer_video(movie["file_id"], caption=movie["caption"])
    else:
        await message.answer("❌ Bunday kodli kino topilmadi.")

    await state.clear()

# =========================
# Habar yuborish (Admin)
# =========================
@dp.message(F.text == "📢 Habar yuborish")
async def send_message_start(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await message.answer("✍️ Habarni yozing:")
    await state.set_state(SendMessage.waiting_text)

@dp.message(SendMessage.waiting_text)
async def send_message_all(message: Message, state: FSMContext):
    text = message.text

    for user_id in users:
        try:
            await bot.send_message(user_id, f"📢 Admin xabari:\n\n{text}")
        except:
            pass

    await message.answer("✅ Habar yuborildi!")
    await state.clear()

# =========================
# Run
# =========================
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())