import os
import sys
import urllib.request
import django

# Configure Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shop_project.settings')
django.setup()

from django.contrib.auth.models import User
from marketplace.models import Category, Product, UserProfile, Order, OrderItem
from django.core.files.base import ContentFile

def seed():
    print("[+] Starting database seeding with realistic photorealistic product images...")

    # Clear existing data
    OrderItem.objects.all().delete()
    Order.objects.all().delete()
    Product.objects.all().delete()
    Category.objects.all().delete()
    UserProfile.objects.all().delete()
    User.objects.all().delete()

    # Ensure media directory exists
    os.makedirs('media/products', exist_ok=True)

    # Create Users
    admin_user = User.objects.create_superuser('admin', 'admin@auramarket.io', 'admin123')
    admin_user.first_name = 'Admin'
    admin_user.last_name = 'User'
    admin_user.save()
    UserProfile.objects.create(
        user=admin_user,
        phone='+1 (555) 019-2834',
        address='100 Tech Blvd, Suite 500',
        city='San Francisco',
        zip_code='94107'
    )

    demo_user = User.objects.create_user('demouser', 'demo@example.com', 'password123')
    demo_user.first_name = 'Alex'
    demo_user.last_name = 'Morgan'
    demo_user.save()
    UserProfile.objects.create(
        user=demo_user,
        phone='+1 (555) 987-6543',
        address='742 Evergreen Terrace',
        city='Springfield',
        zip_code='97477'
    )

    print("[+] Users created (admin / admin123 & demouser / password123)")

    # Create Categories
    cat_audio = Category.objects.create(name='Audio & Sound', icon='🎧')
    cat_wearables = Category.objects.create(name='Smart Wearables', icon='⌚')
    cat_computers = Category.objects.create(name='Workstations & Displays', icon='💻')
    cat_accessories = Category.objects.create(name='Gear Accessories', icon='⌨️')

    print("[+] Categories created")

    # Sample Products Data with Photorealistic Image URLs
    products_data = [
        {
            'category': cat_audio,
            'name': 'Aura Studio ANC Wireless Headphones',
            'description': 'Engineered with custom 40mm beryllium drivers, hybrid active noise cancellation, and a 45-hour battery life. Craft your personal soundscape with zero acoustic distortion.',
            'price': 299.99,
            'old_price': 349.99,
            'stock': 25,
            'is_featured': True,
            'rating': 4.9,
            'review_count': 64,
            'img_url': 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80',
            'filename': 'headphones.jpg',
            'specifications': {
                'Driver Size': '40mm Beryllium',
                'Battery Life': '45 Hours (ANC On)',
                'Connectivity': 'Bluetooth 5.3 / 3.5mm Aux',
                'Weight': '250g',
                'Noise Cancellation': 'Adaptive Hybrid ANC'
            }
        },
        {
            'category': cat_wearables,
            'name': 'Titan Watch Pro Ultra',
            'description': 'Crafted from grade-5 aerospace titanium with a sapphire crystal AMOLED screen. Features real-time ECG monitoring, dual-frequency GPS, and 100m water resistance.',
            'price': 449.00,
            'old_price': 499.00,
            'stock': 18,
            'is_featured': True,
            'rating': 4.8,
            'review_count': 42,
            'img_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80',
            'filename': 'smartwatch.jpg',
            'specifications': {
                'Case Material': 'Aerospace Grade 5 Titanium',
                'Display': '1.92" Ultra-Bright Sapphire AMOLED',
                'Water Resistance': '100 meters (10 ATM)',
                'Sensors': 'ECG, SpO2, Heart Rate, Altimeter'
            }
        },
        {
            'category': cat_computers,
            'name': 'OmniView 34" Curved OLED Monitor',
            'description': 'Immerse yourself in breathtaking visuals with a 240Hz refresh rate, 0.03ms response time, and Quantum Dot OLED panel with 99.3% DCI-P3 color gamut accuracy.',
            'price': 899.99,
            'old_price': 1099.99,
            'stock': 8,
            'is_featured': True,
            'rating': 5.0,
            'review_count': 31,
            'img_url': 'https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=800&q=80',
            'filename': 'monitor.jpg',
            'specifications': {
                'Screen Size': '34-Inch Ultrawide 1800R Curved',
                'Panel Type': 'QD-OLED',
                'Refresh Rate': '240Hz',
                'Response Time': '0.03ms GtG'
            }
        },
        {
            'category': cat_accessories,
            'name': 'Pulse Mechanical Wireless Keyboard',
            'description': 'Low-profile wireless mechanical keyboard featuring hot-swappable tactile switches, CNC anodized aluminum frame, per-key RGB backlighting, and multi-device bluetooth pairing.',
            'price': 159.50,
            'old_price': 189.99,
            'stock': 30,
            'is_featured': False,
            'rating': 4.7,
            'review_count': 28,
            'img_url': 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&q=80',
            'filename': 'keyboard.jpg',
            'specifications': {
                'Layout': '75% Compact',
                'Switch Type': 'Hot-Swappable Gateron Low Profile',
                'Battery': '4000mAh RGB On/Off 100 Hours',
                'Body': 'Anodized CNC Aluminum'
            }
        },
        {
            'category': cat_audio,
            'name': 'Sphere True Wireless Earbuds',
            'description': 'Ultra-compact earbuds featuring spatial audio head tracking, wireless Qi charging case, and active environmental noise suppression for crystal clear calls.',
            'price': 129.99,
            'old_price': 159.99,
            'stock': 40,
            'is_featured': False,
            'rating': 4.6,
            'review_count': 55,
            'img_url': 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?auto=format&fit=crop&w=800&q=80',
            'filename': 'earbuds.jpg',
            'specifications': {
                'Spatial Audio': 'Head Tracking Enabled',
                'Charging Case': 'Qi Wireless + USB-C',
                'Total Playtime': '32 Hours'
            }
        },
        {
            'category': cat_accessories,
            'name': 'Craft Leather Laptop Travel Sleeve',
            'description': 'Handcrafted from full-grain vegetable-tanned Italian leather with soft microfiber internal lining and dedicated magnetic cable pouch.',
            'price': 89.00,
            'old_price': 110.00,
            'stock': 15,
            'is_featured': False,
            'rating': 4.9,
            'review_count': 19,
            'img_url': 'https://images.unsplash.com/photo-1544816155-12df9643f363?auto=format&fit=crop&w=800&q=80',
            'filename': 'sleeve.jpg',
            'specifications': {
                'Material': 'Full-Grain Italian Leather',
                'Compatibility': 'Laptops up to 16-Inch',
                'Lining': 'Scratch-Proof Microfiber'
            }
        },
        {
            'category': cat_computers,
            'name': 'ProCast Studio USB-C Condenser Microphone',
            'description': 'Broadcast-quality 24-bit/192kHz condenser microphone with built-in DSP voice effects, gain lock control, and zero-latency headphone monitoring.',
            'price': 179.99,
            'old_price': 210.00,
            'stock': 12,
            'is_featured': True,
            'rating': 4.8,
            'review_count': 37,
            'img_url': 'https://images.unsplash.com/photo-1590602847861-f357a9332bbc?auto=format&fit=crop&w=800&q=80',
            'filename': 'microphone.jpg',
            'specifications': {
                'Capsule': '3x 14mm Studio Condenser Capsules',
                'Sample Rate': '24-bit / 192kHz',
                'Polar Patterns': 'Cardioid, Omnidirectional, Stereo, Bi-directional'
            }
        },
        {
            'category': cat_accessories,
            'name': 'MagCharge 100W GaN Desktop Station',
            'description': 'Ultra-compact 100W Gallium Nitride (GaN III) fast-charging dock equipped with 3x USB-C Power Delivery ports and 1x USB-A QC 4+ output.',
            'price': 69.99,
            'old_price': 89.99,
            'stock': 50,
            'is_featured': False,
            'rating': 4.7,
            'review_count': 22,
            'img_url': 'https://images.unsplash.com/photo-1583863788434-e58a36330cf0?auto=format&fit=crop&w=800&q=80',
            'filename': 'charger.jpg',
            'specifications': {
                'Technology': 'GaN III Fast Charging',
                'Max Output': '100W Total Power',
                'Ports': '3x USB-C PD 3.0, 1x USB-A QC 4.0'
            }
        }
    ]

    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

    for pdata in products_data:
        file_path = os.path.join('media', 'products', pdata['filename'])
        try:
            req = urllib.request.Request(pdata['img_url'], headers=headers)
            with urllib.request.urlopen(req) as resp, open(file_path, 'wb') as f:
                f.write(resp.read())
            print(f"  [+] Downloaded photorealistic image: {pdata['filename']}")
        except Exception as e:
            print(f"  [-] Failed to download image for {pdata['name']}: {e}")

        product = Product(
            category=pdata['category'],
            name=pdata['name'],
            description=pdata['description'],
            price=pdata['price'],
            old_price=pdata['old_price'],
            stock=pdata['stock'],
            is_featured=pdata['is_featured'],
            rating=pdata['rating'],
            review_count=pdata['review_count'],
            specifications=pdata['specifications'],
            image=f"products/{pdata['filename']}"
        )
        product.save()
        print(f"  + Saved Product: {product.name}")

    print("[+] Database seeding finished successfully!")

if __name__ == '__main__':
    seed()
