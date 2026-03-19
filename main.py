import streamlit as st
from PIL import Image
import os
import matplotlib.pyplot as plt

st.set_page_config(page_title="EC145 Flight Safety Tool", layout="wide")

# Словарь твоих файлов (проверь названия!)
charts = {
    "Общий график HOGE": "hoge_chart.png",
    "Карта Медео (+30°C)": "stwia_medeo_da_m_T30.png",
    "Карта Медео (0°C)": "stwia_medeo_da_m_T0.png",
    "Топографическая карта": "topo_power_final.png"
}

st.sidebar.header("🔧 Настройки")
selected_chart = st.sidebar.selectbox("Выберите слой для анализа:", list(charts.keys()))
img_path = charts[selected_chart]

st.title(f"🚁 Анализ: {selected_chart}")

if os.path.exists(img_path):
    img = Image.open(img_path)

    # Слайдеры
    oat = st.sidebar.slider("Температура за бортом (OAT °C)", -45, 50, 25)
    mass = st.sidebar.slider("Взлетная масса (Mass kg)", 2000, 3585, 3140)

    # Отображение
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.imshow(img)

    # Рисуем линии только если это график, а не карта
    if "График" in selected_chart:
        # Условная калибровка для 1000x1000
        x_px = 100 + (oat + 50) * 8  # пример
        y_px = 850 - (mass - 2000) * 0.4  # пример
        ax.axvline(x=x_px, color='red', linestyle='--', alpha=0.6)
        ax.axhline(y=y_px, color='red', linestyle='--', alpha=0.6)
        ax.plot(x_px, y_px, 'ro', markersize=12, markeredgecolor='white')

    ax.axis('off')
    st.pyplot(fig)

    st.info(f"Выбран файл: {img_path}. Используйте для научной статьи Казавиаспас.")
else:
    st.error(f"Файл {img_path} не найден в папке проекта!")