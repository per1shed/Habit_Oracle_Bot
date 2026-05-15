from aiogram import Router
from aiogram.types import Message, FSInputFile
from aiogram.filters import Command
import pandas as pd
import io
import tempfile

from database import export_user_data
from keyboards import get_dynamic_main_menu

router = Router()

@router.message(Command("export"))
async def export_data(message: Message):
    await message.answer("📊 *Экспортирую ваши данные...* Подождите немного.", parse_mode="Markdown")
    
    user_id = message.from_user.id
    df = await export_user_data(user_id)
    menu = await get_dynamic_main_menu(user_id)
    
    if df.empty:
        await message.answer(
            "📭 *У вас пока нет данных для экспорта.*\n\n"
            "Начните отмечать привычки, и я подготовлю отчёт!",
            parse_mode="Markdown",
            reply_markup=menu
        )
        return
    
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False, encoding='utf-8-sig')
    csv_buffer.seek(0)
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8-sig') as f:
        f.write(csv_buffer.getvalue())
        temp_path = f.name
    
    await message.answer_document(
        document=FSInputFile(temp_path, filename=f"habits_export_{user_id}.csv"),
        caption="📊 *Данные экспортированы!*\n\n"
                "Файл содержит всю историю ваших привычек.",
        parse_mode="Markdown",
        reply_markup=menu
    )
    
    import os
    os.unlink(temp_path)
