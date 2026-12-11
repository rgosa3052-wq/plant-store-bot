
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is not configured")

bot = Bot(token=TOKEN)
dp = Dispatcher()

PRODUCTS = {
    1: {
        "name": "Монстера",
        "price": 850,
        "description": "Красивое тропическое комнатное растение."
    },
    2: {
        "name": "Фикус",
        "price": 650,
        "description": "Популярное декоративное растение."
    },
    3: {
        "name": "Орхидея",
        "price": 950,
        "description": "Элегантное цветущее растение."
    },
    4: {
        "name": "Суккулент",
        "price": 250,
        "description": "Компактное растение для дома."
    },
}

CARTS = {}


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🌿 Каталог растений",
            callback_data="catalog"
        )],
        [InlineKeyboardButton(
            text="🛒 Моя корзина",
            callback_data="cart"
        )],
        [InlineKeyboardButton(
            text="📦 Мои заказы",
            callback_data="orders"
        )],
        [InlineKeyboardButton(
            text="☎️ Связаться с нами",
            callback_data="contact"
        )],
    ])


@dp.message(CommandStart())
async def start(message: Message):
    CARTS.setdefault(message.from_user.id, {})
    await message.answer(
        "🌿 Добро пожаловать в Plant Store!\n\n"
        "Здесь вы можете выбрать растения "
        "и оформить заказ.",
        reply_markup=main_menu()
    )


@dp.callback_query(F.data == "catalog")
async def catalog(callback: CallbackQuery):
    keyboard = []
    for pid, product in PRODUCTS.items():
        keyboard.append([
            InlineKeyboardButton(
                text=f"🌱 {product['name']} — {product['price']} грн",
                callback_data=f"product:{pid}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            text="⬅️ Главное меню",
            callback_data="home"
        )
    ])

    await callback.message.edit_text(
        "🌿 КАТАЛОГ РАСТЕНИЙ\n\nВыберите растение:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=keyboard
        )
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("product:"))
async def product_card(callback: CallbackQuery):
    pid = int(callback.data.split(":")[1])
    product = PRODUCTS[pid]

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🛒 Добавить в корзину",
            callback_data=f"add:{pid}"
        )],
        [InlineKeyboardButton(
            text="⬅️ Назад в каталог",
            callback_data="catalog"
        )],
    ])

    await callback.message.edit_text(
        f"🌱 {product['name']}\n\n"
        f"{product['description']}\n\n"
        f"💰 Цена: {product['price']} грн",
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("add:"))
async def add_to_cart(callback: CallbackQuery):
    pid = int(callback.data.split(":")[1])
    user_id = callback.from_user.id

    CARTS.setdefault(user_id, {})
    CARTS[user_id][pid] = CARTS[user_id].get(pid, 0) + 1

    await callback.answer("Добавлено в корзину! 🌿")


@dp.callback_query(F.data == "cart")
async def show_cart(callback: CallbackQuery):
    cart = CARTS.get(callback.from_user.id, {})

    if not cart:
        await callback.message.edit_text(
            "🛒 Ваша корзина пока пуста.",
            reply_markup=main_menu()
        )
        await callback.answer()
        return

    total = 0
    lines = ["🛒 ВАША КОРЗИНА\n"]

    for pid, quantity in cart.items():
        product = PRODUCTS[pid]
        subtotal = product["price"] * quantity
        total += subtotal
        lines.append(
            f"🌱 {product['name']} × {quantity} — {subtotal} грн"
        )

    lines.append(f"\n💰 Итого: {total} грн")

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📦 Оформить заказ",
            callback_data="checkout"
        )],
        [InlineKeyboardButton(
            text="🌿 Продолжить покупки",
            callback_data="catalog"
        )],
        [InlineKeyboardButton(
            text="⬅️ Главное меню",
            callback_data="home"
        )],
    ])

    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=keyboard
    )
    await callback.answer()


@dp.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery):
    await callback.message.edit_text(
        "📦 Оформление заказа\n\n"
        "Следующим этапом подключим сбор адреса, "
        "выбор доставки и оплату.\n\n"
        "Пока оформление заказов находится в разработке.",
        reply_markup=main_menu()
    )
    await callback.answer()


@dp.callback_query(F.data == "orders")
async def orders(callback: CallbackQuery):
    await callback.message.edit_text(
        "📦 История заказов\n\n"
        "Пока заказов нет.",
        reply_markup=main_menu()
    )
    await callback.answer()


@dp.callback_query(F.data == "contact")
async def contact(callback: CallbackQuery):
    await callback.message.edit_text(
        "☎️ Связаться с магазином\n\n"
        "Контакты магазина добавим в настройках.",
        reply_markup=main_menu()
    )
    await callback.answer()


@dp.callback_query(F.data == "home")
async def home(callback: CallbackQuery):
    await callback.message.edit_text(
        "🌿 Plant Store\n\nВыберите действие:",
        reply_markup=main_menu()
    )
    await callback.answer()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
