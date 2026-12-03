import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'restaurant_system.settings')
django.setup()

from menu.models import MenuItem
from PIL import Image, ImageDraw
import io
from django.core.files.base import ContentFile

# Create sample images for a few menu items
items_with_images = [
    ('Paneer Butter Masala', '#FF6B6B'),
    ('Caesar Salad', '#4ECDC4'), 
    ('Grilled Salmon', '#45B7D1'),
    ('Chocolate Lava Cake', '#8B4513'),
    ('Craft Burger', '#FF8C00')
]

def create_sample_image(name, color):
    img = Image.new('RGB', (400, 300), color)
    draw = ImageDraw.Draw(img)
    
    # Add item name text
    text_lines = name.split()
    y_pos = 120
    for line in text_lines:
        bbox = draw.textbbox((0, 0), line)
        text_width = bbox[2] - bbox[0]
        x_pos = (400 - text_width) // 2
        draw.text((x_pos, y_pos), line, fill='white')
        y_pos += 40
    
    img_io = io.BytesIO()
    img.save(img_io, 'JPEG', quality=85)
    img_io.seek(0)
    return img_io

print("Adding sample images to menu items...")
for item_name, color in items_with_images:
    try:
        menu_item = MenuItem.objects.get(name=item_name)
        img_io = create_sample_image(item_name, color)
        filename = menu_item.name.lower().replace(' ', '_') + '.jpg'
        menu_item.image.save(filename, ContentFile(img_io.read()), save=True)
        menu_item.save()
        print(f'✅ Added image for {item_name}')
    except Exception as e:
        print(f'❌ Error for {item_name}: {e}')

print('Sample images process completed!')
