import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, FSInputFile
from datetime import datetime
import json
import os
import csv

# Вставте сюди ваш токен бота від @BotFather
BOT_TOKEN = "8337276345:AAHcFz8W7KXk_B_sMXUF4-gZQApFbnqu8F0"

# Файл для збереження даних
DATA_FILE = "cartridges.json"
EXPORT_FILE = "cartridges_export.csv"

# Ініціалізація бота
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Стани для FSM
class CartridgeForm(StatesGroup):
    choosing_action = State()
    # Нові записи
    entering_name = State()
    entering_cartridge_number = State()
    entering_model = State()
    entering_serial = State()
    entering_department = State()
    entering_refurbished = State()
    entering_reason = State()
    entering_delivered_date = State()
    entering_picked_date = State()
    entering_returned_date = State()
    entering_invoice_number = State()
    entering_price = State()
    entering_price_with_vat = State()
    entering_notes = State()
    # Повторне здавання
    selecting_department = State()
    selecting_person = State()
    selecting_cartridge = State()
    # Видалення
    delete_selecting_department = State()
    delete_selecting_person = State()
    delete_selecting_cartridge = State()
    # Редагування
    edit_selecting_department = State()
    edit_selecting_person = State()
    edit_selecting_cartridge = State()
    edit_selecting_field = State()
    edit_entering_value = State()

# Функції для роботи з базою даних
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def export_to_csv():
    db = load_data()
    
    with open(EXPORT_FILE, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, delimiter=';')
        
        # Заголовки
        writer.writerow([
            'Дата', 'Час', 'Хто приніс', '№ картриджу', 'Модель', 
            'Серійний номер', 'Відділ', 'Чи відновлювався', 'Причина', 'Дата завезення',
            'Дата забирання', 'Дата повернення на відділ', 
            'Номер рахунку', 'Ціна', 'Сума з ПДВ', 'Примітки'
        ])
        
        # Сортуємо за датою
        sorted_entries = sorted(db.items(), key=lambda x: x[1]['date'] + ' ' + x[1]['time'], reverse=True)
        
        for key, entry in sorted_entries:
            writer.writerow([
                entry['date'],
                entry['time'],
                entry['name'],
                entry['cartridge_number'],
                entry['model'],
                entry['serial'],
                entry['department'],
                'Так' if entry.get('refurbished', False) else 'Ні',
                entry.get('reason', ''),
                entry.get('delivered_date', ''),
                entry.get('picked_date', ''),
                entry.get('returned_date', ''),
                entry.get('invoice_number', ''),
                entry.get('price', ''),
                entry.get('price_with_vat', ''),
                entry.get('notes', '')
            ])

# Команда /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="➕ Новий запис")],
            [KeyboardButton(text="🔄 Повторне здавання")],
            [KeyboardButton(text="📊 Переглянути базу")],
            [KeyboardButton(text="✏️ Редагувати запис")],
            [KeyboardButton(text="📥 Експорт в CSV")],
            [KeyboardButton(text="🗑 Видалити запис")]
        ],
        resize_keyboard=True
    )
    await message.answer(
        "👋 Вітаю! Я бот для обліку картриджів принтерів.\n\n"
        "Оберіть дію:",
        reply_markup=keyboard
    )
    await state.set_state(CartridgeForm.choosing_action)

# Новий запис
@dp.message(CartridgeForm.choosing_action, F.text == "➕ Новий запис")
async def new_cartridge(message: types.Message, state: FSMContext):
    await state.update_data(
        date=datetime.now().strftime("%d.%m.%Y"),
        time=datetime.now().strftime("%H:%M")
    )
    await message.answer("Введіть ім'я особи, яка принесла картридж:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(CartridgeForm.entering_name)

@dp.message(CartridgeForm.entering_name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Введіть номер картриджа:")
    await state.set_state(CartridgeForm.entering_cartridge_number)

@dp.message(CartridgeForm.entering_cartridge_number)
async def process_cartridge_number(message: types.Message, state: FSMContext):
    await state.update_data(cartridge_number=message.text)
    await message.answer("Введіть модель картриджа:")
    await state.set_state(CartridgeForm.entering_model)

@dp.message(CartridgeForm.entering_model)
async def process_model(message: types.Message, state: FSMContext):
    await state.update_data(model=message.text)
    await message.answer("Введіть серійний номер:")
    await state.set_state(CartridgeForm.entering_serial)

@dp.message(CartridgeForm.entering_serial)
async def process_serial(message: types.Message, state: FSMContext):
    await state.update_data(serial=message.text)
    await message.answer("Введіть назву відділу:")
    await state.set_state(CartridgeForm.entering_department)

@dp.message(CartridgeForm.entering_department)
async def process_department(message: types.Message, state: FSMContext):
    await state.update_data(department=message.text)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Так"), KeyboardButton(text="Ні")]
        ],
        resize_keyboard=True
    )
    await message.answer("Чи відновлювався цей картридж?", reply_markup=keyboard)
    await state.set_state(CartridgeForm.entering_refurbished)

@dp.message(CartridgeForm.entering_refurbished)
async def process_refurbished(message: types.Message, state: FSMContext):
    refurbished = message.text.lower() == "так"
    await state.update_data(refurbished=refurbished)
    await message.answer("Введіть причину здавання (або '-' якщо немає):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(CartridgeForm.entering_reason)

@dp.message(CartridgeForm.entering_reason)
async def process_reason(message: types.Message, state: FSMContext):
    await state.update_data(reason=message.text if message.text != "-" else "")
    await message.answer("Дата завезення (ДД.ММ.РРРР або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_delivered_date)

@dp.message(CartridgeForm.entering_delivered_date)
async def process_delivered_date(message: types.Message, state: FSMContext):
    await state.update_data(delivered_date=message.text if message.text != "-" else "")
    await message.answer("Дата забирання (ДД.ММ.РРРР або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_picked_date)

@dp.message(CartridgeForm.entering_picked_date)
async def process_picked_date(message: types.Message, state: FSMContext):
    await state.update_data(picked_date=message.text if message.text != "-" else "")
    await message.answer("Дата повернення на відділ (ДД.ММ.РРРР або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_returned_date)

@dp.message(CartridgeForm.entering_returned_date)
async def process_returned_date(message: types.Message, state: FSMContext):
    await state.update_data(returned_date=message.text if message.text != "-" else "")
    await message.answer("Номер рахунку (або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_invoice_number)

@dp.message(CartridgeForm.entering_invoice_number)
async def process_invoice(message: types.Message, state: FSMContext):
    await state.update_data(invoice_number=message.text if message.text != "-" else "")
    await message.answer("Ціна (або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_price)

@dp.message(CartridgeForm.entering_price)
async def process_price(message: types.Message, state: FSMContext):
    await state.update_data(price=message.text if message.text != "-" else "")
    await message.answer("Сума з ПДВ (або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_price_with_vat)

@dp.message(CartridgeForm.entering_price_with_vat)
async def process_price_vat(message: types.Message, state: FSMContext):
    await state.update_data(price_with_vat=message.text if message.text != "-" else "")
    await message.answer("Примітки (або '-' якщо немає):")
    await state.set_state(CartridgeForm.entering_notes)

@dp.message(CartridgeForm.entering_notes)
async def process_notes(message: types.Message, state: FSMContext):
    data = await state.get_data()
    notes = message.text if message.text != "-" else ""
    
    db = load_data()
    
    record_id = f"{data['department']}_{data['name']}_{data['serial']}_{datetime.now().timestamp()}"
    
    db[record_id] = {
        "date": data['date'],
        "time": data['time'],
        "name": data['name'],
        "cartridge_number": data['cartridge_number'],
        "model": data['model'],
        "serial": data['serial'],
        "department": data['department'],
        "refurbished": data.get('refurbished', False),
        "reason": data.get('reason', ''),
        "delivered_date": data.get('delivered_date', ''),
        "picked_date": data.get('picked_date', ''),
        "returned_date": data.get('returned_date', ''),
        "invoice_number": data.get('invoice_number', ''),
        "price": data.get('price', ''),
        "price_with_vat": data.get('price_with_vat', ''),
        "notes": notes
    }
    
    save_data(db)
    
    await message.answer(
        f"✅ Запис успішно додано!\n\n"
        f"📅 Дата: {data['date']}\n"
        f"⏰ Час: {data['time']}\n"
        f"👤 Хто приніс: {data['name']}\n"
        f"🔢 № картриджу: {data['cartridge_number']}\n"
        f"🖨 Модель: {data['model']}\n"
        f"🆔 Серійний номер: {data['serial']}\n"
        f"🏢 Відділ: {data['department']}",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="➕ Новий запис")],
                [KeyboardButton(text="🔄 Повторне здавання")],
                [KeyboardButton(text="📊 Переглянути базу")],
                [KeyboardButton(text="✏️ Редагувати запис")],
                [KeyboardButton(text="📥 Експорт в CSV")],
                [KeyboardButton(text="🗑 Видалити запис")]
            ],
            resize_keyboard=True
        )
    )
    await state.set_state(CartridgeForm.choosing_action)

# Повторне здавання
@dp.message(CartridgeForm.choosing_action, F.text == "🔄 Повторне здавання")
async def repeat_cartridge(message: types.Message, state: FSMContext):
    db = load_data()
    
    if not db:
        await message.answer("База даних порожня. Спочатку додайте запис.")
        return
    
    departments = set(entry['department'] for entry in db.values())
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=dept)] for dept in sorted(departments)] +
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть відділ:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.selecting_department)

@dp.message(CartridgeForm.selecting_department)
async def process_department_selection(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    await state.update_data(selected_department=message.text)
    
    db = load_data()
    people = set(entry['name'] for entry in db.values() if entry['department'] == message.text)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=person)] for person in sorted(people)] +
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть особу:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.selecting_person)

@dp.message(CartridgeForm.selecting_person)
async def process_person_selection(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    selected_name = message.text
    selected_department = data['selected_department']
    
    db = load_data()
    
    matching_cartridges = [
        (key, entry) for key, entry in db.items()
        if entry['name'] == selected_name and entry['department'] == selected_department
    ]
    
    if matching_cartridges:
        unique_cartridges = {}
        for key, entry in matching_cartridges:
            cart_key = f"{entry['model']} ({entry['serial']})"
            if cart_key not in unique_cartridges:
                unique_cartridges[cart_key] = (key, entry)
        
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text=cart_key)] for cart_key in sorted(unique_cartridges.keys())] +
                     [[KeyboardButton(text="❌ Скасувати")]],
            resize_keyboard=True
        )
        await message.answer("Оберіть картридж:", reply_markup=keyboard)
        await state.update_data(selected_name=selected_name, unique_cartridges=unique_cartridges)
        await state.set_state(CartridgeForm.selecting_cartridge)
    else:
        await message.answer("Не знайдено жодного картриджа для цієї особи.")
        await cmd_start(message, state)

@dp.message(CartridgeForm.selecting_cartridge)
async def update_cartridge_date(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    db = load_data()
    
    unique_cartridges = data.get('unique_cartridges', {})
    if message.text in unique_cartridges:
        original_key, original_entry = unique_cartridges[message.text]
        
        new_record_id = f"{original_entry['department']}_{original_entry['name']}_{original_entry['serial']}_{datetime.now().timestamp()}"
        
        db[new_record_id] = {
            "date": datetime.now().strftime("%d.%m.%Y"),
            "time": datetime.now().strftime("%H:%M"),
            "name": original_entry['name'],
            "cartridge_number": original_entry['cartridge_number'],
            "model": original_entry['model'],
            "serial": original_entry['serial'],
            "department": original_entry['department'],
            "refurbished": original_entry.get('refurbished', False),
            "reason": original_entry.get('reason', ''),
            "delivered_date": original_entry.get('delivered_date', ''),
            "picked_date": original_entry.get('picked_date', ''),
            "returned_date": original_entry.get('returned_date', ''),
            "invoice_number": original_entry.get('invoice_number', ''),
            "price": original_entry.get('price', ''),
            "price_with_vat": original_entry.get('price_with_vat', ''),
            "notes": original_entry.get('notes', '')
        }
        
        save_data(db)
        
        await message.answer(
            f"✅ Новий запис створено!\n\n"
            f"📅 Дата: {db[new_record_id]['date']}\n"
            f"⏰ Час: {db[new_record_id]['time']}\n"
            f"👤 Хто приніс: {db[new_record_id]['name']}\n"
            f"🔢 № картриджу: {db[new_record_id]['cartridge_number']}\n"
            f"🖨 Модель: {db[new_record_id]['model']}\n"
            f"🆔 Серійний номер: {db[new_record_id]['serial']}\n"
            f"🏢 Відділ: {db[new_record_id]['department']}",
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text="➕ Новий запис")],
                    [KeyboardButton(text="🔄 Повторне здавання")],
                    [KeyboardButton(text="📊 Переглянути базу")],
                    [KeyboardButton(text="✏️ Редагувати запис")],
                    [KeyboardButton(text="📥 Експорт в CSV")],
                    [KeyboardButton(text="🗑 Видалити запис")]
                ],
                resize_keyboard=True
            )
        )
        await state.set_state(CartridgeForm.choosing_action)

# Перегляд бази
@dp.message(CartridgeForm.choosing_action, F.text == "📊 Переглянути базу")
async def view_database(message: types.Message):
    db = load_data()
    
    if not db:
        await message.answer("База даних порожня.")
        return
    
    sorted_entries = sorted(db.items(), key=lambda x: x[1]['date'] + ' ' + x[1]['time'], reverse=True)
    
    response = "📊 База даних картриджів:\n\n"
    
    for key, entry in sorted_entries[:10]:
        response += (
            f"📅 {entry['date']} ⏰ {entry['time']}\n"
            f"👤 Хто приніс: {entry['name']}\n"
            f"🔢 № картриджу: {entry['cartridge_number']}\n"
            f"🖨 Модель: {entry['model']}\n"
            f"🆔 Серійний номер: {entry['serial']}\n"
            f"🏢 Відділ: {entry['department']}\n"
            f"♻️ Відновлювався: {'Так' if entry.get('refurbished', False) else 'Ні'}\n"
        )
        if entry.get('reason'):
            response += f"📝 Причина: {entry['reason']}\n"
        if entry.get('delivered_date'):
            response += f"📦 Дата завезення: {entry['delivered_date']}\n"
        if entry.get('picked_date'):
            response += f"✅ Дата забирання: {entry['picked_date']}\n"
        if entry.get('returned_date'):
            response += f"🔙 Дата повернення: {entry['returned_date']}\n"
        if entry.get('invoice_number'):
            response += f"📄 № рахунку: {entry['invoice_number']}\n"
        if entry.get('price'):
            response += f"💰 Ціна: {entry['price']}\n"
        if entry.get('price_with_vat'):
            response += f"💵 Сума з ПДВ: {entry['price_with_vat']}\n"
        if entry.get('notes'):
            response += f"📌 Примітки: {entry['notes']}\n"
        response += f"{'='*40}\n\n"
    
    if len(sorted_entries) > 10:
        response += f"📋 Показано 10 з {len(sorted_entries)} записів.\n💡 Для повного списку використайте 'Експорт в CSV'"
    
    if len(response) > 4000:
        chunks = [response[i:i+4000] for i in range(0, len(response), 4000)]
        for chunk in chunks:
            await message.answer(chunk)
    else:
        await message.answer(response)

# Експорт в CSV
@dp.message(CartridgeForm.choosing_action, F.text == "📥 Експорт в CSV")
async def export_database(message: types.Message):
    db = load_data()
    
    if not db:
        await message.answer("База даних порожня. Немає що експортувати.")
        return
    
    try:
        export_to_csv()
        
        file = FSInputFile(EXPORT_FILE)
        await message.answer_document(
            file,
            caption=f"📊 Експорт бази даних картриджів\n"
                   f"📅 Дата експорту: {datetime.now().strftime('%d.%m.%Y %H:%M')}\n"
                   f"📝 Всього записів: {len(db)}"
        )
    except Exception as e:
        await message.answer(f"❌ Помилка при експорті: {str(e)}")

# Редагування запису
@dp.message(CartridgeForm.choosing_action, F.text == "✏️ Редагувати запис")
async def edit_cartridge_start(message: types.Message, state: FSMContext):
    db = load_data()
    
    if not db:
        await message.answer("База даних порожня. Немає що редагувати.")
        return
    
    departments = set(entry['department'] for entry in db.values())
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=dept)] for dept in sorted(departments)] + 
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть відділ для редагування:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.edit_selecting_department)

@dp.message(CartridgeForm.edit_selecting_department)
async def edit_select_department(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    await state.update_data(edit_department=message.text)
    
    db = load_data()
    people = set(entry['name'] for entry in db.values() if entry['department'] == message.text)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=person)] for person in sorted(people)] +
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть особу:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.edit_selecting_person)

@dp.message(CartridgeForm.edit_selecting_person)
async def edit_select_person(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    await state.update_data(edit_name=message.text)
    
    db = load_data()
    
    matching = [(k, e) for k, e in db.items() 
                if e['name'] == message.text and e['department'] == data['edit_department']]
    
    if matching:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text=f"{e['date']} {e['time']} - {e['model']} ({e['serial']})")] 
                     for k, e in matching] +
                     [[KeyboardButton(text="❌ Скасувати")]],
            resize_keyboard=True
        )
        await state.update_data(matching_for_edit=matching)
        await message.answer("Оберіть запис для редагування:", reply_markup=keyboard)
        await state.set_state(CartridgeForm.edit_selecting_cartridge)

@dp.message(CartridgeForm.edit_selecting_cartridge)
async def edit_select_cartridge(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    matching = data.get('matching_for_edit', [])
    
    for key, entry in matching:
        display_text = f"{entry['date']} {entry['time']} - {entry['model']} ({entry['serial']})"
        if message.text == display_text:
            await state.update_data(edit_key=key, edit_entry=entry)
            
            keyboard = ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text="♻️ Чи відновлювався")],
                    [KeyboardButton(text="📝 Причина")],
                    [KeyboardButton(text="📦 Дата завезення")],
                    [KeyboardButton(text="✅ Дата забирання")],
                    [KeyboardButton(text="🔙 Дата повернення")],
                    [KeyboardButton(text="📄 Номер рахунку")],
                    [KeyboardButton(text="💰 Ціна")],
                    [KeyboardButton(text="💵 Сума з ПДВ")],
                    [KeyboardButton(text="📌 Примітки")],
                    [KeyboardButton(text="❌ Скасувати")]
                ],
                resize_keyboard=True
            )
            
            await message.answer(
                f"Редагування запису:\n\n"
                f"📅 {entry['date']} {entry['time']}\n"
                f"👤 {entry['name']}\n"
                f"🖨 {entry['model']} ({entry['serial']})\n\n"
                f"Оберіть поле для редагування:",
                reply_markup=keyboard
            )
            await state.set_state(CartridgeForm.edit_selecting_field)
            return

@dp.message(CartridgeForm.edit_selecting_field)
async def edit_select_field(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    field_mapping = {
        "♻️ Чи відновлювався": "refurbished",
        "📝 Причина": "reason",
        "📦 Дата завезення": "delivered_date",
        "✅ Дата забирання": "picked_date",
        "🔙 Дата повернення": "returned_date",
        "📄 Номер рахунку": "invoice_number",
        "💰 Ціна": "price",
        "💵 Сума з ПДВ": "price_with_vat",
        "📌 Примітки": "notes"
    }
    
    if message.text in field_mapping:
        field_name = field_mapping[message.text]
        await state.update_data(edit_field=field_name)
        
        data = await state.get_data()
        
        # Спеціальна обробка для поля "Чи відновлювався"
        if field_name == "refurbished":
            keyboard = ReplyKeyboardMarkup(
                keyboard=[
                    [KeyboardButton(text="Так"), KeyboardButton(text="Ні")]
                ],
                resize_keyboard=True
            )
            current_value = data['edit_entry'].get(field_name, False)
            await message.answer(
                f"Поточне значення: {'Так' if current_value else 'Ні'}\n\n"
                f"Оберіть нове значення:",
                reply_markup=keyboard
            )
        else:
            current_value = data['edit_entry'].get(field_name, '')
            await message.answer(
                f"Поточне значення: {current_value if current_value else '(порожньо)'}\n\n"
                f"Введіть нове значення (або '-' для очищення):",
                reply_markup=ReplyKeyboardRemove()
            )
        
        await state.set_state(CartridgeForm.edit_entering_value)

@dp.message(CartridgeForm.edit_entering_value)
async def edit_save_value(message: types.Message, state: FSMContext):
    data = await state.get_data()
    db = load_data()
    
    key = data['edit_key']
    field = data['edit_field']
    
    # Спеціальна обробка для поля "Чи відновлювався"
    if field == "refurbished":
        new_value = message.text.lower() == "так"
    else:
        new_value = message.text if message.text != "-" else ""
    
    db[key][field] = new_value
    save_data(db)
    
    # Форматування відображення значення
    if field == "refurbished":
        display_value = "Так" if new_value else "Ні"
    else:
        display_value = new_value if new_value else "(порожньо)"
    
    await message.answer(
        f"✅ Поле успішно оновлено!\n\n"
        f"Нове значення: {display_value}",
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text="➕ Новий запис")],
                [KeyboardButton(text="🔄 Повторне здавання")],
                [KeyboardButton(text="📊 Переглянути базу")],
                [KeyboardButton(text="✏️ Редагувати запис")],
                [KeyboardButton(text="📥 Експорт в CSV")],
                [KeyboardButton(text="🗑 Видалити запис")]
            ],
            resize_keyboard=True
        )
    )
    await state.set_state(CartridgeForm.choosing_action)

# Видалення запису
@dp.message(CartridgeForm.choosing_action, F.text == "🗑 Видалити запис")
async def delete_cartridge_start(message: types.Message, state: FSMContext):
    db = load_data()
    
    if not db:
        await message.answer("База даних порожня. Немає що видаляти.")
        return
    
    departments = set(entry['department'] for entry in db.values())
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=dept)] for dept in sorted(departments)] + 
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть відділ для видалення:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.delete_selecting_department)

@dp.message(CartridgeForm.delete_selecting_department)
async def delete_select_department(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    await state.update_data(delete_department=message.text)
    
    db = load_data()
    people = set(entry['name'] for entry in db.values() if entry['department'] == message.text)
    
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=person)] for person in sorted(people)] +
                 [[KeyboardButton(text="❌ Скасувати")]],
        resize_keyboard=True
    )
    
    await message.answer("Оберіть особу:", reply_markup=keyboard)
    await state.set_state(CartridgeForm.delete_selecting_person)

@dp.message(CartridgeForm.delete_selecting_person)
async def delete_select_person(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    await state.update_data(delete_name=message.text)
    
    db = load_data()
    
    matching = [(k, e) for k, e in db.items() 
                if e['name'] == message.text and e['department'] == data['delete_department']]
    
    if matching:
        keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text=f"{e['date']} {e['time']} - {e['model']} ({e['serial']})")] 
                     for k, e in matching] +
                     [[KeyboardButton(text="❌ Скасувати")]],
            resize_keyboard=True
        )
        await state.update_data(matching_for_delete=matching)
        await message.answer("Оберіть запис для видалення:", reply_markup=keyboard)
        await state.set_state(CartridgeForm.delete_selecting_cartridge)

@dp.message(CartridgeForm.delete_selecting_cartridge)
async def delete_confirm(message: types.Message, state: FSMContext):
    if message.text == "❌ Скасувати":
        await cmd_start(message, state)
        return
    
    data = await state.get_data()
    db = load_data()
    
    matching = data.get('matching_for_delete', [])
    for key, entry in matching:
        display_text = f"{entry['date']} {entry['time']} - {entry['model']} ({entry['serial']})"
        if message.text == display_text:
            del db[key]
            save_data(db)
            
            await message.answer(
                f"🗑 Запис видалено!\n\n"
                f"📅 {entry['date']} {entry['time']}\n"
                f"👤 {entry['name']}\n"
                f"🖨 {entry['model']}\n"
                f"🆔 {entry['serial']}",
                reply_markup=ReplyKeyboardMarkup(
                    keyboard=[
                        [KeyboardButton(text="➕ Новий запис")],
                        [KeyboardButton(text="🔄 Повторне здавання")],
                        [KeyboardButton(text="📊 Переглянути базу")],
                        [KeyboardButton(text="✏️ Редагувати запис")],
                        [KeyboardButton(text="📥 Експорт в CSV")],
                        [KeyboardButton(text="🗑 Видалити запис")]
                    ],
                    resize_keyboard=True
                )
            )
            await state.set_state(CartridgeForm.choosing_action)
            return

# Запуск бота
async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())