import os
import django
import requests
from io import BytesIO
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'restaurant_system.settings')
django.setup()

from menu.models import MenuItem
from django.core.files.base import ContentFile

# Alternative real food image URLs for remaining menu items
remaining_images = {
    'Caesar Salad': [
        'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1550304943-4f24f04aeace?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1411876744408-2e0a6c4d665b?w=400&h=300&fit=crop'
    ],
    'Grilled Salmon': [
        'https://images.unsplash.com/photo-1467003781864-3abc32c43330?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1534422298391-e819e0a7911c?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1504674900247-087d468b65d8?w=400&h=300&fit=crop'
    ],
    'Ribeye Steak': [
        'https://images.unsplash.com/photo-1546823994-9ed632e5d1c7?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1546964195-67f0e6c438a2?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1534464498355-4f2cd9c7505c?w=400&h=300&fit=crop'
    ],
    'Margherita Pizza': [
        'https://images.unsplash.com/photo-1593560708920-61e9839d91ff?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1534308553199-4118b9913738?w=400&h=300&fit=crop'
    ],
    'Craft Burger': [
        'https://images.unsplash.com/photo-1568901346376-9c5a5eea29c2?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1563612112298-789c8a2c2783?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1550547380-ecc6beeea727?w=400&h=300&fit=crop'
    ],
    'Mushroom Risotto': [
        'https://images.unsplash.com/photo-1473093226795-af9932a75f89?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1586236963816-3b8e1a7fdd2e?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1518717188529-4e7f1e6d1b9e?w=400&h=300&fit=crop'
    ],
    'Fish Tacos': [
        'https://images.unsplash.com/photo-1562967916-eb82237df338?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1553621041-fa0df00d9f94?w=400&h=300&fit=crop',
        'https://images.unsplash.com/photo-1525602727600-e55f3eebfe54?w=400&h=300&fit=crop'
    ]
}

def download_image(url):
    """Download image from URL"""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return BytesIO(response.content)
    except Exception as e:
        return None

print("Downloading remaining real food images...")
success_count = 0

for item_name, url_list in remaining_images.items():
    try:
        menu_item = MenuItem.objects.get(name=item_name)
        image_downloaded = False
        
        # Try each URL in the list
        for i, image_url in enumerate(url_list):
            img_data = download_image(image_url)
            if img_data:
                # Save to menu item
                filename = f'{menu_item.name.lower().replace(" ", "_").replace(",", "")}.jpg'
                menu_item.image.save(filename, ContentFile(img_data.read()), save=True)
                menu_item.save()
                print(f'✅ Added real image for {item_name} (URL {i+1})')
                success_count += 1
                image_downloaded = True
                break
            else:
                print(f'❌ Failed URL {i+1} for {item_name}')
        
        if not image_downloaded:
            print(f'❌ All URLs failed for {item_name}')
            
    except MenuItem.DoesNotExist:
        print(f'❌ Menu item not found: {item_name}')
    except Exception as e:
        print(f'❌ Error for {item_name}: {e}')

print(f'\nAdditional images: {success_count}/{len(remaining_images)} added successfully!')
print('Visit http://127.0.0.1:8000/menu/ to see all the real food images!')
