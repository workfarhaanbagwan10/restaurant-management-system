import os
import django
import requests
from io import BytesIO
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'restaurant_system.settings')
django.setup()

from menu.models import MenuItem
from django.core.files.base import ContentFile

# Real food image URLs for each menu item
menu_item_images = {
    'Paneer Butter Masala': 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90?w=400&h=300&fit=crop',
    'Caesar Salad': 'https://images.unsplash.com/photo-1550304943-4f24f04aeace?w=400&h=300&fit=crop',
    'Grilled Salmon': 'https://images.unsplash.com/photo-1467003781864-3abc32c43330?w=400&h=300&fit=crop',
    'Ribeye Steak': 'https://images.unsplash.com/photo-1546823994-9ed632e5d1c7?w=400&h=300&fit=crop',
    'Margherita Pizza': 'https://images.unsplash.com/photo-1593560708920-61e9839d91ff?w=400&h=300&fit=crop',
    'Chocolate Lava Cake': 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&h=300&fit=crop',
    'Craft Burger': 'https://images.unsplash.com/photo-1568901346376-9c5a5eea29c2?w=400&h=300&fit=crop',
    'Chicken Tikka Masala': 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90?w=400&h=300&fit=crop',
    'Vegetable Pad Thai': 'https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=400&h=300&fit=crop',
    'Mushroom Risotto': 'https://images.unsplash.com/photo-1473093226795-af9932a75f89?w=400&h=300&fit=crop',
    'Fish Tacos': 'https://images.unsplash.com/photo-1562967916-eb82237df338?w=400&h=300&fit=crop',
    'Tiramisu': 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?w=400&h=300&fit=crop'
}

def download_image(url):
    """Download image from URL"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return BytesIO(response.content)
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return None

print("Downloading real food images for menu items...")
success_count = 0
total_count = len(menu_item_images)

for item_name, image_url in menu_item_images.items():
    try:
        menu_item = MenuItem.objects.get(name=item_name)
        
        # Download image
        img_data = download_image(image_url)
        if img_data:
            # Save to menu item
            filename = f'{menu_item.name.lower().replace(" ", "_").replace(",", "")}.jpg'
            menu_item.image.save(filename, ContentFile(img_data.read()), save=True)
            menu_item.save()
            print(f'✅ Added real image for {item_name}')
            success_count += 1
        else:
            print(f'❌ Failed to download image for {item_name}')
            
    except MenuItem.DoesNotExist:
        print(f'❌ Menu item not found: {item_name}')
    except Exception as e:
        print(f'❌ Error for {item_name}: {e}')

print(f'\nCompleted: {success_count}/{total_count} images added successfully!')
print('Visit http://127.0.0.1:8000/menu/ to see the real food images!')
