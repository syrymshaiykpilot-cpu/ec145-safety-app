import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import srtm
import os

# Укажи путь к папке, где лежат твои .hgt файлы (N43E077.hgt)
SRTM_DIR = 'C:/data/srtm/'
data_handler = srtm.get_data(local_cache_dir=SRTM_DIR)

# --- КООРДИНАТЫ И МАРШРУТ (Медео - Чимбулак) ---
lat_range = np.linspace(43.12, 43.18, 100)
lon_range = np.linspace(77.02, 77.09, 100)
lon_grid, lat_grid = np.meshgrid(lon_range, lat_range)

# Координаты Плотины Медео (Ориентир)
dam_lat = 43.152
dam_lon = 77.058

# Планируемый маршрут (пунктир на графике)
route_lons = [77.03, 77.05, 77.07, 77.08]
route_lats = [43.13, 43.15, 43.16, 43.17]

print("Извлечение рельефа...")
elevations = np.zeros(lat_grid.shape)
for i in range(lat_grid.shape[0]):
    for j in range(lat_grid.shape[1]):
        alt = data_handler.get_elevation(lat_grid[i, j], lon_grid[i, j])
        elevations[i, j] = alt if alt is not None else 0


# Основная функция для генерации одного кадра с изолиниями
def generate_stwia_frame_with_contours(time_min, cloud_base, turbulence_zone=None):
    flight_alt = cloud_base  # Высота полета привязана к кромке облаков (VFR)
    margin = 100

    # Карта рисков (базовая, по рельефу)
    risk_map = np.zeros_like(elevations)
    risk_map[elevations > (flight_alt - margin)] = 1
    risk_map[elevations >= flight_alt] = 2

    # Добавляем динамический фактор STWIA (турбулентность)
    if turbulence_zone:
        lon_mask = (lon_grid >= turbulence_zone[0]) & (lon_grid <= turbulence_zone[1])
        lat_mask = (lat_grid >= turbulence_zone[2]) & (lat_grid <= turbulence_zone[3])
        risk_map[lon_mask & lat_mask] = 2

    # --- ВИЗУАЛИЗАЦИЯ ---
    fig = plt.figure(figsize=(12, 11))

    # 1. Заливка рельефа
    contour_f = plt.contourf(lon_grid, lat_grid, elevations, cmap='terrain', levels=30, alpha=0.5)
    plt.colorbar(contour_f, label='Высота рельефа (м)')

    # 2. ИЗОЛИНИИ (через каждые 100м)
    levels = np.arange(1300, 3300, 100)
    contours = plt.contour(lon_grid, lat_grid, elevations, levels=levels, colors='black', linewidths=0.5)
    plt.clabel(contours, inline=True, fontsize=8, fmt='%d', colors='black')

    # 3. Сетка рисков STWIA
    c_map = ListedColormap(['none', 'yellow', 'red'])
    plt.pcolormesh(lon_grid, lat_grid, risk_map, cmap=c_map, alpha=0.3, shading='auto')

    # 4. Маршрут
    plt.plot(route_lons, route_lats, 'b--o', markersize=6, label='Планируемый маршрут')

    # 5. ДОБАВЛЕНИЕ ПЛОТИНЫ МЕДЕО (Ориентир)
    plt.plot(dam_lon, dam_lat, 'ks', markersize=10, label='Плотина Медео')
    plt.text(dam_lon + 0.001, dam_lat + 0.001, 'ПЛОТИНА МЕДЕО', fontsize=9, fontweight='bold',
             bbox=dict(facecolor='white', alpha=0.7, edgecolor='none'))

    # Отмечаем конфликт
    for lon, lat in zip(route_lons, route_lats):
        alt = data_handler.get_elevation(lat, lon)
        if alt is not None and alt >= flight_alt:
            plt.plot(lon, lat, 'rx', markersize=15, mew=3)

    # Оформление
    status = "КОНФЛИКТ!" if np.any(risk_map[elevations >= flight_alt]) else "Безопасно"
    plt.title(
        f'Динамический анализ STWIA (T={time_min} мин)\nОблачность: {cloud_base}м, Ориентир: Плотина Медео, Статус: {status}')
    plt.xlabel('Долгота')
    plt.ylabel('Широта')
    plt.legend(loc='upper left')
    plt.grid(alpha=0.2, linestyle='--')

    filename = f'stwia_medeo_dam_T{time_min}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f'Кадр сохранен: {filename}')
    plt.close(fig)


# --- ГЕНЕРАЦИЯ ---
generate_stwia_frame_with_contours(time_min=0, cloud_base=2500)
generate_stwia_frame_with_contours(time_min=15, cloud_base=2100)
generate_stwia_frame_with_contours(time_min=30, cloud_base=1900, turbulence_zone=[77.06, 77.08, 43.15, 43.17])

print("\nСерия рисунков с Плотиной Медео готова!")