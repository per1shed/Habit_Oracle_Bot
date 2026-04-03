from aiogram import Router, F
from aiogram.types import Message, FSInputFile
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import io
import pandas as pd

from database import get_detailed_stats, get_user_goals
from keyboards import main_menu

router = Router()


@router.message(F.text == "📊 Статистика")
async def show_stats(message: Message):
    user_id = message.from_user.id

    # Получаем данные
    df = await get_detailed_stats(user_id, days=30)
    goals = await get_user_goals(user_id)

    if df.empty:
        await message.answer(
            "📊 У вас пока нет данных для статистики.\n\n"
            "Начните отмечать спорт, сон и работу, и я буду показывать ваши графики! 📈",
            reply_markup=main_menu,
        )
        return

    # Создаём текстовую статистику
    stats_text = await create_text_stats(df, goals)
    await message.answer(stats_text, parse_mode="Markdown")

    # Создаём и отправляем график
    chart = await create_stats_chart(df, goals, message.from_user.id)
    if chart:
        await message.answer_photo(
            photo=FSInputFile(chart), caption="📈 Ваш прогресс за последние 30 дней"
        )

    # Удаляем временный файл
    import os

    if chart and os.path.exists(chart):
        os.remove(chart)


async def create_text_stats(df: pd.DataFrame, goals: dict):
    """Создаёт текстовую статистику"""
    stats = []

    # Инициализируем переменные
    sport_days = 0
    avg_sleep = 0
    work_days = 0

    # Статистика по спорту
    sport_data = df[df["action_type"] == "sport"]
    if not sport_data.empty:
        sport_days = len(sport_data)
        sport_rate = sport_days / 30 * 100
        stats.append(f"🏋️ *Спорт:* {sport_days} дней из 30 ({sport_rate:.0f}%)")
        stats.append(f"   🎯 Цель: {goals['sport']} дней в неделю")
        if sport_days >= goals["sport"] * 4:
            stats.append(f"   ✅ Отлично! Вы выполняете план!")
        elif sport_days >= goals["sport"] * 2:
            stats.append(f"   📈 Хороший прогресс, можно улучшить")
        else:
            stats.append(f"   ⚠️ Старайтесь заниматься чаще")
    else:
        stats.append("🏋️ *Спорт:* Нет данных")

    # Статистика по сну
    sleep_data = df[df["action_type"] == "sleep"]
    if not sleep_data.empty:
        avg_sleep = sleep_data["value"].mean()
        stats.append(f"😴 *Сон:* {avg_sleep:.1f} часов в среднем")
        stats.append(f"   🎯 Цель: {goals['sleep']} часов")
        if avg_sleep >= goals["sleep"]:
            stats.append(f"   ✅ Идеальный режим сна!")
        elif avg_sleep >= goals["sleep"] - 1:
            stats.append(f"   📈 Хорошо, но можно спать немного больше")
        else:
            stats.append(f"   ⚠️ Недостаток сна влияет на здоровье")
    else:
        stats.append("😴 *Сон:* Нет данных")

    # Статистика по работе
    work_data = df[df["action_type"] == "work"]
    if not work_data.empty:
        work_days = len(work_data)
        work_rate = work_days / 30 * 100
        stats.append(f"💼 *Работа:* {work_days} дней из 30 ({work_rate:.0f}%)")
        stats.append(f"   🎯 Цель: {goals['work']} дней в неделю")
        if work_days >= goals["work"] * 4:
            stats.append(f"   ✅ Высокая продуктивность!")
        elif work_days >= goals["work"] * 2:
            stats.append(f"   📈 Хороший ритм работы")
        else:
            stats.append(f"   ⚠️ Можно работать активнее")
    else:
        stats.append("💼 *Работа:* Нет данных")

    # Общая оценка (только если есть данные)
    stats.append("\n📊 *Общая оценка:*")
    if sport_days > 0 or work_days > 0 or avg_sleep > 0:
        if (
            sport_days >= goals["sport"] * 4
            and avg_sleep >= goals["sleep"]
            and work_days >= goals["work"] * 4
        ):
            stats.append("🎉 Отлично! Вы на пике продуктивности!")
        elif sport_days >= goals["sport"] * 2 and avg_sleep >= goals["sleep"] - 1:
            stats.append("🌟 Хороший прогресс! Продолжайте в том же духе!")
        else:
            stats.append(
                "💪 Есть куда расти. Каждый день - это шаг к лучшей версии себя!"
            )
    else:
        stats.append("📝 Отмечайте привычки, чтобы получать персональные рекомендации!")

    return "\n".join(stats)


async def create_stats_chart(df: pd.DataFrame, goals: dict, user_id: int):
    """Создаёт график статистики"""
    try:
        # Подготовка данных
        df["date"] = pd.to_datetime(df["date"])

        # Создаём график
        fig, axes = plt.subplots(3, 1, figsize=(10, 12), sharex=True)

        # График спорта
        sport_data = df[df["action_type"] == "sport"]
        if not sport_data.empty:
            sport_daily = sport_data.set_index("date").resample("D").max().fillna(0)
            axes[0].bar(
                sport_daily.index, sport_daily["value"], color="green", alpha=0.7
            )
            axes[0].set_ylabel("Спорт (дни)", fontsize=10)
            axes[0].set_title("Физическая активность", fontsize=12)
            axes[0].grid(True, alpha=0.3)
            axes[0].set_ylim(0, 1)
        else:
            axes[0].text(
                0.5,
                0.5,
                "Нет данных",
                ha="center",
                va="center",
                transform=axes[0].transAxes,
            )
            axes[0].set_title("Физическая активность", fontsize=12)

        # График сна
        sleep_data = df[df["action_type"] == "sleep"]
        if not sleep_data.empty:
            sleep_daily = sleep_data.set_index("date").resample("D").mean().fillna(0)
            axes[1].plot(
                sleep_daily.index,
                sleep_daily["value"],
                color="blue",
                marker="o",
                linewidth=2,
            )
            axes[1].axhline(
                y=goals["sleep"],
                color="red",
                linestyle="--",
                label=f"Цель: {goals['sleep']} ч",
            )
            axes[1].set_ylabel("Сон (часы)", fontsize=10)
            axes[1].set_title("Режим сна", fontsize=12)
            axes[1].legend()
            axes[1].grid(True, alpha=0.3)
            axes[1].set_ylim(0, 12)
        else:
            axes[1].text(
                0.5,
                0.5,
                "Нет данных",
                ha="center",
                va="center",
                transform=axes[1].transAxes,
            )
            axes[1].set_title("Режим сна", fontsize=12)

        # График работы
        work_data = df[df["action_type"] == "work"]
        if not work_data.empty:
            work_daily = work_data.set_index("date").resample("D").max().fillna(0)
            axes[2].bar(
                work_daily.index, work_daily["value"], color="orange", alpha=0.7
            )
            axes[2].set_ylabel("Работа (дни)", fontsize=10)
            axes[2].set_title("Рабочая активность", fontsize=12)
            axes[2].grid(True, alpha=0.3)
            axes[2].set_ylim(0, 1)
        else:
            axes[2].text(
                0.5,
                0.5,
                "Нет данных",
                ha="center",
                va="center",
                transform=axes[2].transAxes,
            )
            axes[2].set_title("Рабочая активность", fontsize=12)

        # Форматирование дат
        for ax in axes:
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%d.%m"))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

        plt.xlabel("Дата", fontsize=10)
        plt.tight_layout()

        # Сохраняем в буфер
        buf = io.BytesIO()
        plt.savefig(buf, format="png", dpi=100, bbox_inches="tight")
        buf.seek(0)

        # Сохраняем временный файл
        temp_file = f"temp_stats_{user_id}.png"
        with open(temp_file, "wb") as f:
            f.write(buf.getvalue())

        plt.close()
        return temp_file

    except Exception as e:
        print(f"Error creating chart: {e}")
        return None
