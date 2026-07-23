"""Генерация иконки коня для панели задач."""
from PIL import Image, ImageDraw, ImageFont
import os

SIZE = 256
icon_path = os.path.join(os.path.dirname(__file__), "horse_icon.ico")

# Создаём изображение
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Фон — круг
bg_color = (59, 142, 208, 255)  # #3b8ed0
r = SIZE // 2 - 8
cx = cy = SIZE // 2
# Рисуем круг через эллипс
draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=bg_color)

# Рисуем силуэт коня (упрощённый)
# Используем шрифт Segoe UI Emoji для эмодзи коня
try:
    font = ImageFont.truetype("C:\\Windows\\Fonts\\seguiemj.ttf", 160)
except (OSError, IOError):
    try:
        font = ImageFont.truetype("C:\\Windows\\Fonts\\arial.ttf", 160)
    except (OSError, IOError):
        font = ImageFont.load_default()

# Рисуем эмодзи коня
text = "🐴"
bbox = draw.textbbox((0, 0), text, font=font)
tw = bbox[2] - bbox[0]
th = bbox[3] - bbox[1]
tx = cx - tw // 2 - bbox[0]
ty = cy - th // 2 - bbox[1] - 10
draw.text((tx, ty), text, fill="white", font=font)

# Сохраняем как ICO
img.save(icon_path, format="ICO", sizes=[(256, 256)])
print(f"Иконка создана: {icon_path}")
