import asyncio
import json
import os
import random

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, BotCommand
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from config import TOKEN, ADMIN_ID
from matnlar import *

dp = Dispatcher()
FOYDALANUVCHILAR = []
OYINLAR = []
VAZIFALAR = []
DATA_FILE = "users.json"

ID, TIL, ISM, SINF, TEL, REKORD = 0, 1, 2, 3, 4, 5

class Royxat(StatesGroup):
    ism = State()
    sinf = State()
    telefon = State()

class IsmOzgartirish(StatesGroup):
    ism = State()

class Kalkulyator(StatesGroup):
    misol = State()

class Adminga(StatesGroup):
    xabar = State()

def yuklash():
    global FOYDALANUVCHILAR, VAZIFALAR
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                FOYDALANUVCHILAR = data.get("foydalanuvchilar", [])
                VAZIFALAR = data.get("vazifalar", [])
        except Exception:
            FOYDALANUVCHILAR = []
            VAZIFALAR = []

def saqlash():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"foydalanuvchilar": FOYDALANUVCHILAR, "vazifalar": VAZIFALAR},
                  f, ensure_ascii=False, indent=2)

def topish(user_id):
    for f in FOYDALANUVCHILAR:
        if f[ID] == user_id:
            return f
    return None

def foydalanuvchi(user_id):
    f = topish(user_id)
    if f is None:
        f = [user_id, 0, "", "", "", 0]
        FOYDALANUVCHILAR.append(f)
        saqlash()
    return f

def til(user_id):
    f = topish(user_id)
    if f is None:
        return 0
    return f[TIL]

def tugma(matn, data):
    return InlineKeyboardButton(text=matn, callback_data=data)

def til_tugmalari():
    return InlineKeyboardMarkup(inline_keyboard=[[
        tugma("🇺🇿 O‘zbekcha", "til_0"),
        tugma("🇷🇺 Русский", "til_1"),
        tugma("🇬🇧 English", "til_2")
    ]])

def asosiy_menu(t):
    rows = [
        [KeyboardButton(text=TUGMA_JADVAL[t]), KeyboardButton(text=TUGMA_VAZIFA[t])],
        [KeyboardButton(text=TUGMA_VIK[t]), KeyboardButton(text=TUGMA_REYTING[t])],
        [KeyboardButton(text=TUGMA_KALK[t]), KeyboardButton(text=TUGMA_MASLAHAT[t])],
        [KeyboardButton(text=TUGMA_PROFIL[t]), KeyboardButton(text=TUGMA_SOZ[t])],
        [KeyboardButton(text=TUGMA_ADMIN[t]), KeyboardButton(text=TUGMA_HELP[t])]
    ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)

async def menyu_yubor(message, f, salom=False):
    t = f[TIL]
    if salom:
        await message.answer(SALOM[t].format(f[ISM]))
    await message.answer(MENU_SARL[t], reply_markup=asosiy_menu(t))

async def tilni_och(message):
    await message.answer(TIL_TANLA[0] + "\n" + TIL_TANLA[1] + "\n" + TIL_TANLA[2],
                         reply_markup=til_tugmalari())

def royxatdan_otgan(f):
    return f is not None and f[TEL] != ""

def ism_togri(s):
    return 2 <= len(s) <= 30 and s.replace(" ", "").isalpha()

def sinf_tugmalari():
    rows = []
    qator = []
    for n in range(5, 12):
        qator.append(tugma(str(n) + "-sinf", "sinf_" + str(n)))
        if len(qator) == 4:
            rows.append(qator)
            qator = []
    if len(qator) > 0:
        rows.append(qator)
    return InlineKeyboardMarkup(inline_keyboard=rows)

def sozlama_tugmalari(t):
    return InlineKeyboardMarkup(inline_keyboard=[
        [tugma(TIL_OZG[t], "sozlama_til")],
        [tugma(ISM_OZG[t], "sozlama_ism")]
    ])

def kun_tugmalari(t):
    rows = []
    for i in range(0, 6, 2):
        rows.append([
            tugma(KUNLAR[t][i], "kun_" + str(i)),
            tugma(KUNLAR[t][i+1], "kun_" + str(i+1))
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)

async def profil_korsat(message, f):
    t = f[TIL]
    await message.answer(PROFIL[t].format(f[ISM], f[SINF], f[TEL], f[REKORD], TIL_NOMI[t]),
                         reply_markup=sozlama_tugmalari(t))

async def viktorina_savoli(message, f, game):
    t = f[TIL]
    raqam = game[1]
    a = random.randint(2, 12)
    b = random.randint(2, 12)
    amal = random.choice(["+", "-", "×"])
    if amal == "+":
        javob = a + b
    else:
        if amal == "-":
            javob = a - b
        else:
            javob = a * b
    game[3] = javob
    savol = str(a) + " " + amal + " " + str(b)
    variantlar = [javob]
    while len(variantlar) < 4:
        v = javob + random.randint(-6, 6)
        if v not in variantlar:
            variantlar.append(v)
    random.shuffle(variantlar)
    rows = []
    qator = []
    for v in variantlar:
        qator.append(tugma(str(v), "javob_" + str(v)))
        if len(qator) == 2:
            rows.append(qator)
            qator = []
    markup = InlineKeyboardMarkup(inline_keyboard=rows)
    await message.answer(SAVOL[t].format(raqam, savol), reply_markup=markup)

@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await menyu_yubor(message, f, True)
    else:
        foydalanuvchi(message.from_user.id)
        await tilni_och(message)

@dp.message(Command("til"))
async def til_buyruq(message: Message):
    foydalanuvchi(message.from_user.id)
    await tilni_och(message)

@dp.callback_query(F.data.startswith("til_"))
async def til_tanlandi(callback: CallbackQuery, state: FSMContext):
    t = int(callback.data.split("_")[1])
    f = foydalanuvchi(callback.from_user.id)
    f[TIL] = t
    saqlash()
    await callback.answer()
    await callback.message.edit_text(TIL_SAQLANDI[t])
    if royxatdan_otgan(f):
        await callback.message.answer(MENU_SARL[t], reply_markup=asosiy_menu(t))
    else:
        await state.set_state(Royxat.ism)
        await callback.message.answer(ISM_SOra[t])

@dp.message(Command("bekor"))
async def bekor(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    t = 0
    if f is not None:
        t = f[TIL]
    await message.answer(BEKOR[t], reply_markup=ReplyKeyboardRemove())
    if royxatdan_otgan(f):
        await message.answer(MENU_SARL[t], reply_markup=asosiy_menu(t))

@dp.message(Command("help"))
async def help_buyruq(message: Message):
    await message.answer(YORDAM[til(message.from_user.id)])

@dp.message(Command("profil"))
async def profil_buyruq(message: Message):
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await profil_korsat(message, f)
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(Royxat.ism, F.text)
async def ism_ol(message: Message, state: FSMContext):
    f = foydalanuvchi(message.from_user.id)
    t = f[TIL]
    ism = message.text.strip()
    if ism_togri(ism):
        f[ISM] = ism
        saqlash()
        await state.set_state(Royxat.sinf)
        await message.answer(SINF_SOra[t], reply_markup=sinf_tugmalari())
    else:
        await message.answer(ISM_XATO[t])

@dp.message(Royxat.ism)
async def ism_xato(message: Message):
    await message.answer(ISM_XATO[til(message.from_user.id)])

@dp.callback_query(F.data.startswith("sinf_"))
async def sinf_tanlandi(callback: CallbackQuery, state: FSMContext):
    f = foydalanuvchi(callback.from_user.id)
    f[SINF] = callback.data.split("_")[1]
    await state.set_state(Royxat.telefon)
    t = f[TIL]
    tel_markup = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]],
        resize_keyboard=True, one_time_keyboard=True
    )
    await callback.answer()
    await callback.message.answer(TEL_SOra[t], reply_markup=tel_markup)

@dp.message(Royxat.telefon, F.contact)
async def telefon_ol(message: Message, state: FSMContext):
    f = foydalanuvchi(message.from_user.id)
    t = f[TIL]
    if message.contact.user_id == message.from_user.id:
        f[TEL] = message.contact.phone_number
        saqlash()
        await state.clear()
        await message.answer(ROYXAT_TUG[t], reply_markup=ReplyKeyboardRemove())
        await menyu_yubor(message, f, True)
    else:
        await message.answer(TEL_BOSHQA[t])

@dp.message(Royxat.telefon)
async def telefon_xato(message: Message):
    await message.answer(TEL_XATO[til(message.from_user.id)])

@dp.message(Command("til"))
async def til_buyruq_ikkinchi(message: Message):
    await tilni_och(message)

@dp.message(Command("profil"))
async def profil_ikkinchi(message: Message):
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await profil_korsat(message, f)
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(Command("help"))
async def help_ikkinchi(message: Message):
    await message.answer(YORDAM[til(message.from_user.id)])

@dp.callback_query(F.data == "sozlama_til")
async def sozlama_til(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(TIL_TANLA[til(callback.from_user.id)], reply_markup=til_tugmalari())

@dp.callback_query(F.data == "sozlama_ism")
async def sozlama_ism(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(IsmOzgartirish.ism)
    await callback.message.answer(ISM_SOra[til(callback.from_user.id)])

@dp.message(IsmOzgartirish.ism, F.text)
async def yangi_ism(message: Message, state: FSMContext):
    f = foydalanuvchi(message.from_user.id)
    t = f[TIL]
    ism = message.text.strip()
    if ism_togri(ism):
        f[ISM] = ism
        saqlash()
        await state.clear()
        await message.answer(ISM_SAQLANDI[t].format(ism))
        await message.answer(MENU_SARL[t], reply_markup=asosiy_menu(t))
    else:
        await message.answer(ISM_XATO[t])

@dp.message(IsmOzgartirish.ism)
async def yangi_ism_xato(message: Message):
    await message.answer(ISM_XATO[til(message.from_user.id)])

@dp.message(F.text.in_(TUGMA_HELP))
async def help_tugma(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(YORDAM[til(message.from_user.id)])

@dp.message(F.text.in_(TUGMA_PROFIL))
async def profil_tugma(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await profil_korsat(message, f)
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(F.text.in_(TUGMA_SOZ))
async def soz_tugma(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await message.answer(TIL_OZG[f[TIL]] + "\n" + ISM_OZG[f[TIL]], reply_markup=sozlama_tugmalari(f[TIL]))
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(F.text.in_(TUGMA_JADVAL))
async def jadval(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await message.answer(KUN_TANLA[f[TIL]], reply_markup=kun_tugmalari(f[TIL]))
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.callback_query(F.data.startswith("kun_"))
async def kun_tanlandi(callback: CallbackQuery):
    f = topish(callback.from_user.id)
    t = til(callback.from_user.id)
    i = int(callback.data.split("_")[1])
    matn = "📅 " + KUNLAR[t][i] + "\n"
    for n, dars in enumerate(JADVAL[i], 1):
        matn += str(n) + ". " + dars + "\n"
    await callback.answer()
    await callback.message.edit_text(matn, reply_markup=kun_tugmalari(t))

@dp.message(F.text.in_(TUGMA_VAZIFA))
async def uy_vazifa(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        if len(VAZIFALAR) == 0:
            await message.answer(VAZIFA_YOQ[f[TIL]])
        else:
            matn = ""
            for i, v in enumerate(VAZIFALAR, 1):
                matn += str(i) + ". " + v + "\n"
            await message.answer(matn)
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(Command("vazifa"))
async def vazifa_qosh(message: Message, command: CommandObject):
    if message.from_user.id != ADMIN_ID:
        await message.answer(ADMIN_YOQ[til(message.from_user.id)])
    else:
        if command.args is None:
            await message.answer("Yozilishi: /vazifa Matematika: 45-misol")
        else:
            VAZIFALAR.append(command.args)
            saqlash()
            await message.answer(ADMIN_QOSH[0].format(len(VAZIFALAR)))

@dp.message(Command("tozala"))
async def vazifa_tozala(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer(ADMIN_YOQ[til(message.from_user.id)])
    else:
        VAZIFALAR.clear()
        saqlash()
        await message.answer(ADMIN_TOZ[0])

@dp.message(F.text.in_(TUGMA_VIK))
async def viktorina(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        game = [message.from_user.id, 1, 0, 0]
        OYINLAR.append(game)
        await message.answer(VIK_BOSH[f[TIL]])
        await viktorina_savoli(message, f, game)
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.callback_query(F.data.startswith("javob_"))
async def javob(callback: CallbackQuery):
    f = topish(callback.from_user.id)
    game = None
    for g in OYINLAR:
        if g[0] == callback.from_user.id:
            game = g
    if game is None:
        await callback.answer("O‘yin topilmadi.", show_alert=True)
        return
    t = f[TIL]
    tanlov = int(callback.data.split("_")[1])
    if tanlov == game[3]:
        game[2] += 1
        natija = TOGRI[t]
    else:
        natija = NOTO[t].format(game[3])
    await callback.answer()
    await callback.message.edit_text(callback.message.text + "\n\n" + natija)
    game[1] += 1
    if game[1] <= 5:
        await viktorina_savoli(callback.message, f, game)
    else:
        if game[2] > f[REKORD]:
            f[REKORD] = game[2]
            saqlash()
        await callback.message.answer(NATIJA[t].format(game[2]))
        OYINLAR.remove(game)

@dp.message(F.text.in_(TUGMA_REYTING))
async def reyting(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if not royxatdan_otgan(f):
        await message.answer(AVVAL[til(message.from_user.id)])
        return
    eng_yaxshilar = []
    nusxa = []
    for u in FOYDALANUVCHILAR:
        if royxatdan_otgan(u) and u[REKORD] > 0:
            nusxa.append(u)
    while len(eng_yaxshilar) < 5 and len(nusxa) > 0:
        eng_katta = nusxa[0]
        for u in nusxa:
            if u[REKORD] > eng_katta[REKORD]:
                eng_katta = u
        eng_yaxshilar.append(eng_katta)
        nusxa.remove(eng_katta)
    if len(eng_yaxshilar) == 0:
        await message.answer(REYTING_BOSh[f[TIL]])
    else:
        matn = "🏆 TOP 5\n"
        for i, u in enumerate(eng_yaxshilar, 1):
            matn += str(i) + ". 🧠 " + u[ISM] + " (" + str(u[SINF]) + "-sinf) — " + str(u[REKORD]) + "\n"
        await message.answer(matn)

@dp.message(F.text.in_(TUGMA_KALK))
async def kalk_boshlash(message: Message, state: FSMContext):
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await state.set_state(Kalkulyator.misol)
        await message.answer(KALK_KIR[f[TIL]])
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(Kalkulyator.misol, F.text)
async def kalk_yech(message: Message, state: FSMContext):
    t = til(message.from_user.id)
    qismlar = message.text.split()
    if len(qismlar) != 3:
        await message.answer(KALK_FORMAT[t])
        return
    try:
        a = float(qismlar[0])
        b = float(qismlar[2])
        amal = qismlar[1]
        if amal == "+":
            natija = a + b
        else:
            if amal == "-":
                natija = a - b
            else:
                if amal == "*":
                    natija = a * b
                else:
                    if amal == "/":
                        if b == 0:
                            await message.answer(KALK_NOL[t])
                            return
                        natija = a / b
                    else:
                        await message.answer(KALK_FORMAT[t])
                        return
        if natija == int(natija):
            natija = int(natija)
        await message.answer("🧠 " + qismlar[0] + " " + amal + " " + qismlar[2] + " = " + str(natija))
    except Exception:
        await message.answer(KALK_FORMAT[t])

@dp.message(F.text.in_(TUGMA_MASLAHAT))
async def maslahat(message: Message, state: FSMContext):
    await state.clear()
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await message.answer("💡 " + random.choice(MASLAHATLAR)[f[TIL]])
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(F.text.in_(TUGMA_ADMIN))
async def adminga_boshlash(message: Message, state: FSMContext):
    f = topish(message.from_user.id)
    if royxatdan_otgan(f):
        await state.set_state(Adminga.xabar)
        await message.answer("Xabaringizni yozing:")
    else:
        await message.answer(AVVAL[til(message.from_user.id)])

@dp.message(Adminga.xabar, F.text)
async def adminga_yubor(message: Message, state: FSMContext):
    f = topish(message.from_user.id)
    t = f[TIL]
    xabar = ADM_XABAR[0].format(f[ISM], f[SINF], message.from_user.id, message.text)
    try:
        await message.bot.send_message(ADMIN_ID, xabar)
        await message.answer(ADMga[t])
    except Exception:
        await message.answer("Xabarni yuborib bo‘lmadi. Keyinroq urinib ko‘ring.")
    await state.clear()

@dp.message(Command("statistika"))
async def statistika(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer(ADMIN_YOQ[til(message.from_user.id)])
    else:
        jami = len(FOYDALANUVCHILAR)
        royxat = 0
        tillar = [0, 0, 0]
        for u in FOYDALANUVCHILAR:
            if royxatdan_otgan(u):
                royxat += 1
            tillar[u[TIL]] += 1
        await message.answer(ADMIN_STAT[0].format(jami, royxat, tillar[0], tillar[1], tillar[2], len(VAZIFALAR)))

@dp.message(Command("elon"))
async def elon(message: Message, command: CommandObject):
    if message.from_user.id != ADMIN_ID:
        await message.answer(ADMIN_YOQ[til(message.from_user.id)])
    else:
        if command.args is None:
            await message.answer("Yozilishi: /elon E'lon matni")
        else:
            yuborildi = 0
            for u in FOYDALANUVCHILAR:
                if royxatdan_otgan(u):
                    try:
                        await message.bot.send_message(u[ID], "📢 " + command.args)
                        yuborildi += 1
                    except Exception:
                        pass
            await message.answer(ELON_TUG[0].format(yuborildi))

@dp.message()
async def boshqa(message: Message):
    await message.answer(TUSHUNMADIM[til(message.from_user.id)])

async def main():
    yuklash()
    bot = Bot(token=TOKEN)
    await bot.set_my_commands([
        BotCommand(command="start", description="Botni boshlash"),
        BotCommand(command="til", description="Tilni o‘zgartirish"),
        BotCommand(command="profil", description="Profil"),
        BotCommand(command="bekor", description="Amalni bekor qilish"),
        BotCommand(command="help", description="Yordam")
    ])
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    if TOKEN == "BU_YERGA_BOTFATHER_TOKENINGIZNI_QOYING":
        print("Avval config.py faylida TOKEN ni kiriting!")
    else:
        asyncio.run(main())
