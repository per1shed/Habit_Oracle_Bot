from aiogram import Router, F
from aiogram.types import Message, FSInputFile
import pandas as pd
import io
import tempfile

from database import export_user_data
from keyboards import main_menu

router = Router()

@router.message(F.text == "📥 Экспорт данных")
async def export_data(message: Message):
    await message.answer("📊 Экспортирую ваши данные... Подождите немного.")
    
    df = await export_user_data(message.from_user.id)
    
    if df.empty:
        await message.answer(
            "📭 У вас пока нет данных для экспорта.\n\n"
            "Начните отмечать свои привычки, и я смогу подготовить отчёт!",
            reply_markup=main_menu
        )
        return
    
    # Создаём CSV файл
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False, encoding='utf-8-sig')
    csv_buffer.seek(0)
    
    # Создаём временный файл
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8-sig') as f:
        f.write(csv_buffer.getvalue())
        temp_path = f.name
    
    # Отправляем файл
    await message.answer_document(
        document=FSInputFile(temp_path, filename=f"habits_export_{message.from_user.id}.csv"),
        caption="📊 Ваши данные успешно экспортированы!\n\n"
                "Файл содержит всю историю ваших привычек.",
        reply_markup=main_menu
    )
    
    # Удаляем временный файл
    import os
    os.unlink(temp_path)