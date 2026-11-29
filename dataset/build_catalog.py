"""
Generates 150+ realistic synthetic Navratri outfit records and crisp SVG illustrative card assets.
"""
import os
import csv
import json

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
OUTFITS_IMG_DIR = os.path.join(BASE_DIR, 'static', 'images', 'outfits')
CSV_PATH = os.path.join(BASE_DIR, 'dataset', 'navratri_outfits.csv')

os.makedirs(OUTFITS_IMG_DIR, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'dataset'), exist_ok=True)

# Templates for generating diverse 150+ catalog items
GENDERS = ['Female', 'Male', 'Unisex']

MALE_STYLES = [
    {
        'name': 'Traditional Gujarati Kediyu and Chorno Set',
        'category': 'Traditional',
        'style': 'Traditional Gujarati',
        'fabrics': ['Pure Cotton', 'Khadi Cotton', 'Cotton Blend'],
        'comforts': ['Maximum Freedom of Movement', 'Breathable Fabric'],
        'events': ['Traditional Garba', 'Dandiya Night'],
        'venues': ['Outdoor Ground', 'Open-Air Festival'],
        'accessories': 'Traditional Mojari, Gujarati Pheto, Kamarbandh, Dandiya Sticks',
        'embroidery': 'Authentic Mirror Work and Cowrie Shells',
        'desc': 'Authentic flared Gujarati Kediyu top paired with loose pleated chorno pants, accented with mirror work and pompom laces.'
    },
    {
        'name': 'Festive Raw Silk Kurta Dhoti Ensemble',
        'category': 'Traditional',
        'style': 'Royal and Premium',
        'fabrics': ['Raw Silk Blend', 'Chanderi Silk'],
        'comforts': ['Regular Comfort', 'Heavy Embroidery'],
        'events': ['Family Celebration', 'Traditional Garba', 'Corporate or Professional Event'],
        'venues': ['Indoor Hall', 'Banquet Hall'],
        'accessories': 'Embroidered Mojari, Gold Zari Dupatta, Brooch',
        'embroidery': 'Zari & Resham Neckline Work',
        'desc': 'Elegantly tailored silk kurta accompanied by pre-stitched dhoti pants, ideal for evening aarti and festival gatherings.'
    },
    {
        'name': 'Asymmetric Indo-Western Garba Jacket & Kurta',
        'category': 'Indo-Western',
        'style': 'Modern and Trendy',
        'fabrics': ['Linen Silk', 'Rayon Blend', 'Cotton Satin'],
        'comforts': ['Lightweight and Comfortable', 'Maximum Freedom of Movement'],
        'events': ['College Navratri', 'Navratri Party', 'Dandiya Night'],
        'venues': ['College Campus', 'Club or Party Venue', 'Open-Air Festival'],
        'accessories': 'Leather Loafers, Minimal Cuff Bracelet, Metallic Dandiya Sticks',
        'embroidery': 'Geometric Thread Accents',
        'desc': 'Contemporary diagonal cut jacket over slim fit kurta with tapered trousers for a dynamic fusion look.'
    },
    {
        'name': 'Kutch Hand-Embroidered Festival Waistcoat Set',
        'category': 'Fusion',
        'style': 'Bold and Festive',
        'fabrics': ['Handloom Cotton', 'Slub Cotton'],
        'comforts': ['Breathable Fabric', 'Lightweight and Comfortable'],
        'events': ['College Navratri', 'Dandiya Night', 'Family Celebration'],
        'venues': ['Outdoor Ground', 'College Campus', 'Home Celebration'],
        'accessories': 'Kolhapuri Sandals, Wooden Dandiya Sticks, Ethnic Stole',
        'embroidery': 'Kutch Threadwork & Mirror Accents',
        'desc': 'Vibrant embroidered sleeveless koti worn over a solid neutral cotton kurta for effortless festive charm.'
    },
    {
        'name': 'Minimalist Monochrome Kurta Pajama',
        'category': 'Western',
        'style': 'Minimalist',
        'fabrics': ['Linen', 'Organic Cotton'],
        'comforts': ['Lightweight and Comfortable', 'Breathable Fabric'],
        'events': ['Corporate or Professional Event', 'Home Celebration'],
        'venues': ['Indoor Hall', 'Home Celebration'],
        'accessories': 'Minimalist Leather Juttis, Analog Watch',
        'embroidery': 'Minimal Accents',
        'desc': 'Clean lines, mandarin collar, and breathable weave crafted for subdued festive elegance and comfort.'
    },
    {
        'name': 'Brocade Angrakha Festive Sherwani Jacket',
        'category': 'Traditional',
        'style': 'Royal and Premium',
        'fabrics': ['Banarasi Brocade', 'Chanderi Silk'],
        'comforts': ['Heavy Embroidery', 'Regular Comfort'],
        'events': ['Family Celebration', 'Banquet Hall', 'Traditional Garba'],
        'venues': ['Banquet Hall', 'Indoor Hall'],
        'accessories': 'Silk Turban, Embroidered Juttis, Pearl Brooch',
        'embroidery': 'Rich Banarasi Weave & Resham Work',
        'desc': 'Regal crossover Angrakha jacket with side tie-ups and gold zari borders designed for high festive elegance.'
    },
    {
        'name': 'Modern Draped Cowl Kurta & Trousers',
        'category': 'Indo-Western',
        'style': 'Modern and Trendy',
        'fabrics': ['Satin Blend', 'Modal Cotton'],
        'comforts': ['Maximum Freedom of Movement', 'Lightweight and Comfortable'],
        'events': ['College Navratri', 'Navratri Party'],
        'venues': ['College Campus', 'Club or Party Venue'],
        'accessories': 'Modern Loafers, Silver Cuff, LED Dandiya Sticks',
        'embroidery': 'Sleek Metallic Piping',
        'desc': 'Sculpted cowl drape on the side hemline offering contemporary movement and effortless Garba agility.'
    }
]

FEMALE_STYLES = [
    {
        'name': 'Authentic Kutch Mirror Work Chaniya Choli',
        'category': 'Traditional',
        'style': 'Traditional Gujarati',
        'fabrics': ['Cotton Canvas', 'Khadi Cotton', 'Pure Cotton'],
        'comforts': ['Maximum Freedom of Movement', 'Breathable Fabric'],
        'events': ['Traditional Garba', 'Dandiya Night'],
        'venues': ['Outdoor Ground', 'Open-Air Festival'],
        'accessories': 'Oxidized Silver Jhumkas, Colorful Bangles, Maang Tikka, Embroidered Potli',
        'embroidery': 'Authentic Mirror Work & Rabari Stitch',
        'desc': 'Full circle flared ghaghra with handcrafted Gujarati mirror work, matching blouse, and bandhani dupatta with latkans.'
    },
    {
        'name': 'Regal Heavy Embroidered Navratri Lehenga Choli',
        'category': 'Traditional',
        'style': 'Royal and Premium',
        'fabrics': ['Art Silk', 'Georgette', 'Velvet Accent'],
        'comforts': ['Heavy Embroidery', 'Regular Comfort'],
        'events': ['Traditional Garba', 'Family Celebration', 'Banquet Hall'],
        'venues': ['Indoor Hall', 'Banquet Hall'],
        'accessories': 'Kundan Necklace Set, Glass Bangles, Statement Kamarbandh, Heels',
        'embroidery': 'Gota Patti and Zari Work',
        'desc': 'Splendid heavy flared lehenga embellished with rich golden zari borders and intricate festive motifs.'
    },
    {
        'name': 'Contemporary Flared Crop Top & Skirt Fusion',
        'category': 'Indo-Western',
        'style': 'Modern and Trendy',
        'fabrics': ['Georgette', 'Organza', 'Crepe'],
        'comforts': ['Lightweight and Comfortable', 'Maximum Freedom of Movement'],
        'events': ['College Navratri', 'Navratri Party'],
        'venues': ['College Campus', 'Club or Party Venue', 'Indoor Hall'],
        'accessories': 'Geometric Silver Earrings, Layered Choker, Block Heel Sandals',
        'embroidery': 'Sequins & Thread Work',
        'desc': 'Tiered organza skirt paired with an off-shoulder embroidered bustier for an effortless modern festive silhouette.'
    },
    {
        'name': 'Floral Printed Festive Anarkali Kurti Set',
        'category': 'Western',
        'style': 'Simple and Elegant',
        'fabrics': ['Rayon', 'Pure Cotton', 'Mulmul'],
        'comforts': ['Lightweight and Comfortable', 'Breathable Fabric'],
        'events': ['Home Celebration', 'Corporate or Professional Event', 'Family Celebration'],
        'venues': ['Home Celebration', 'Indoor Hall', 'Banquet Hall'],
        'accessories': 'Oxidized Silver Chandbalis, Mojaris, Matching Clutch',
        'embroidery': 'Minimal Accents',
        'desc': 'Flowing floor-length Anarkali with delicate prints and minimal border trim, offering day-long ease and grace.'
    },
    {
        'name': 'Boho Mirror-Work Shrug & Palazzo Ensemble',
        'category': 'Fusion',
        'style': 'Bold and Festive',
        'fabrics': ['Cotton Flex', 'Georgette'],
        'comforts': ['Lightweight and Comfortable', 'Maximum Freedom of Movement'],
        'events': ['College Navratri', 'Dandiya Night', 'Navratri Party'],
        'venues': ['College Campus', 'Open-Air Festival', 'Club or Party Venue'],
        'accessories': 'Afghani Tribal Choker, Silver Haathphool, Flat Juttis',
        'embroidery': 'Mirror Work & Tassel Borders',
        'desc': 'High-waist wide-leg palazzo paired with an embroidered crop top and long flowing mirror-work jacket shrug.'
    },
    {
        'name': 'Traditional Bandhani Tie-Dye Flared Ghaghra',
        'category': 'Traditional',
        'style': 'Traditional Gujarati',
        'fabrics': ['Pure Cotton', 'Mulmul'],
        'comforts': ['Breathable Fabric', 'Maximum Freedom of Movement'],
        'events': ['Traditional Garba', 'Dandiya Night'],
        'venues': ['Outdoor Ground', 'Open-Air Festival'],
        'accessories': 'Brass Bangles, Thread Jhumkas, Colorful Waist Belt',
        'embroidery': 'Authentic Bandhej Dye & Cowrie Embellishment',
        'desc': 'Heritage Gujarati red and yellow dot-dye flared skirt with hand-stitched mirror border and matching blouse.'
    },
    {
        'name': 'Modern Pre-Draped Navratri Saree Gown',
        'category': 'Fusion',
        'style': 'Modern and Trendy',
        'fabrics': ['Georgette', 'Satin Lycra'],
        'comforts': ['Regular Comfort', 'Lightweight and Comfortable'],
        'events': ['Navratri Party', 'Corporate or Professional Event', 'Banquet Hall'],
        'venues': ['Banquet Hall', 'Club or Party Venue'],
        'accessories': 'Contemporary Crystal Danglers, Sleek Minaudière',
        'embroidery': 'Sequins Trim',
        'desc': 'Pre-stitched pleats with an attached pallu and an embroidered designer blouse for quick and glamorous dressing.'
    }
]

UNISEX_STYLES = [
    {
        'name': 'Mirror-Work Embroidered Festive Koti & Kurta',
        'category': 'Traditional',
        'style': 'Traditional Gujarati',
        'fabrics': ['Pure Cotton', 'Handloom Khadi'],
        'comforts': ['Breathable Fabric', 'Maximum Freedom of Movement'],
        'events': ['Traditional Garba', 'Dandiya Night', 'College Navratri'],
        'venues': ['Outdoor Ground', 'Open-Air Festival'],
        'accessories': 'Dandiya Sticks, Traditional Mojari, Ethnic Stole',
        'embroidery': 'Authentic Mirror Work',
        'desc': 'Versatile celebratory cotton set with intricate Kutch mirror jacket suitable for both men and women dancers.'
    },
    {
        'name': 'Contemporary Handloom Bandhej Overcoat Set',
        'category': 'Fusion',
        'style': 'Modern and Trendy',
        'fabrics': ['Chanderi Cotton', 'Linen Blend'],
        'comforts': ['Lightweight and Comfortable', 'Regular Comfort'],
        'events': ['Family Celebration', 'Corporate or Professional Event'],
        'venues': ['Indoor Hall', 'College Campus'],
        'accessories': 'Leather Mojaris, Neutral Silk Scarf',
        'embroidery': 'Bandhani Print with Subtle Thread Trim',
        'desc': 'Structured festive overshirt layered over neutral trousers or dhoti pants, merging traditional resist-dye with modern cut.'
    },
    {
        'name': 'Minimalist Khadi Festive Kurta Set',
        'category': 'Western',
        'style': 'Minimalist',
        'fabrics': ['Organic Khadi', 'Pure Linen'],
        'comforts': ['Lightweight and Comfortable', 'Breathable Fabric'],
        'events': ['Home Celebration', 'Corporate or Professional Event'],
        'venues': ['Home Celebration', 'Indoor Hall'],
        'accessories': 'Cotton Festive Scarf, Flat Juttis',
        'embroidery': 'Minimal Accents',
        'desc': 'Refined neutral organic khadi outfit with subtle piping, comfortable for warm evenings and temple ceremonies.'
    }
]

COLORS_PALETTE = [
    {'name': 'Yellow', 'hex': '#EAB308', 'secondary': 'Red', 'comp': ['Yellow', 'Orange', 'Red', 'Multicolour'], 'days': '1,2,7'},
    {'name': 'Green', 'hex': '#16A34A', 'secondary': 'Gold', 'comp': ['Green', 'Yellow', 'Multicolour', 'White'], 'days': '2,3,6'},
    {'name': 'Grey', 'hex': '#64748B', 'secondary': 'Silver', 'comp': ['Grey', 'White', 'Black', 'Blue'], 'days': '3,4'},
    {'name': 'Orange', 'hex': '#EA580C', 'secondary': 'Yellow', 'comp': ['Orange', 'Yellow', 'Red', 'Multicolour'], 'days': '4,5,1'},
    {'name': 'White', 'hex': '#F8FAFC', 'secondary': 'Red', 'comp': ['White', 'Red', 'Blue', 'Multicolour'], 'days': '5,1,9'},
    {'name': 'Red', 'hex': '#DC2626', 'secondary': 'Black', 'comp': ['Red', 'Orange', 'Yellow', 'Black', 'Multicolour'], 'days': '6,7,8'},
    {'name': 'Royal Blue', 'hex': '#2563EB', 'secondary': 'Gold', 'comp': ['Royal Blue', 'Blue', 'White', 'Silver'], 'days': '7,8,9'},
    {'name': 'Pink', 'hex': '#EC4899', 'secondary': 'Silver', 'comp': ['Pink', 'White', 'Purple', 'Multicolour'], 'days': '8,9,2'},
    {'name': 'Purple', 'hex': '#9333EA', 'secondary': 'Gold', 'comp': ['Purple', 'Pink', 'Blue', 'Multicolour'], 'days': '9,1,8'},
    {'name': 'Black', 'hex': '#1E293B', 'secondary': 'Orange', 'comp': ['Black', 'Orange', 'Red', 'Multicolour', 'Yellow'], 'days': '1,2,3,4,5,6,7,8,9'},
    {'name': 'Multicolour', 'hex': '#F59E0B', 'secondary': 'Mirror', 'comp': ['Multicolour', 'Yellow', 'Green', 'Red', 'Orange', 'Royal Blue', 'Pink', 'Purple', 'White', 'Black'], 'days': '1,2,3,4,5,6,7,8,9'}
]

BUDGET_TIERS = [
    {'min': 350.0, 'max': 499.0, 'tier': 'Under ₹500'},
    {'min': 650.0, 'max': 950.0, 'tier': '₹500–₹1,000'},
    {'min': 1200.0, 'max': 1850.0, 'tier': '₹1,000–₹2,000'},
    {'min': 2200.0, 'max': 2900.0, 'tier': '₹2,000–₹3,000'},
    {'min': 3400.0, 'max': 4800.0, 'tier': '₹3,000–₹5,000'},
    {'min': 5500.0, 'max': 8200.0, 'tier': 'Above ₹5,000'}
]

import html

def generate_svg_image(filepath, title, primary_color_hex, secondary_color_hex, gender, category):
    """Generates an aesthetic SVG fashion illustration placeholder with ornate festive motifs."""
    safe_title = html.escape(title[:42])
    svg_content = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 500" width="100%" height="100%">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0f172a" />
      <stop offset="100%" stop-color="#1e1b4b" />
    </linearGradient>
    <linearGradient id="primaryGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{primary_color_hex}" />
      <stop offset="100%" stop-color="{secondary_color_hex}" />
    </linearGradient>
    <radialGradient id="mirrorGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9" />
      <stop offset="100%" stop-color="#cbd5e1" stop-opacity="0.2" />
    </radialGradient>
    <filter id="shadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000000" flood-opacity="0.4"/>
    </filter>
  </defs>

  <!-- Background -->
  <rect width="400" height="500" rx="16" fill="url(#bgGrad)"/>
  
  <!-- Festive Arch Pattern -->
  <path d="M 40,80 Q 200,10 360,80 L 360,470 Q 200,490 40,470 Z" fill="none" stroke="#f59e0b" stroke-width="1.5" stroke-opacity="0.3" stroke-dasharray="4,4"/>
  <circle cx="200" cy="50" r="18" fill="none" stroke="#f59e0b" stroke-width="1.5"/>
  <circle cx="200" cy="50" r="4" fill="#f59e0b"/>

  <!-- Dandiya / Garba Accent Sticks in Background -->
  <line x1="80" y1="120" x2="320" y2="340" stroke="#f59e0b" stroke-width="4" stroke-linecap="round" opacity="0.25"/>
  <line x1="320" y1="120" x2="80" y2="340" stroke="#f97316" stroke-width="4" stroke-linecap="round" opacity="0.25"/>

  <!-- Main Fashion Silhouette Card -->
  <g filter="url(#shadow)" transform="translate(60, 90)">
    <!-- Base Mannequin / Outfit Silhouette -->
    <!-- Garment Top -->
    <path d="M 100,30 L 180,30 L 220,100 L 180,120 L 160,80 L 160,160 L 120,160 L 120,80 L 100,120 L 60,100 Z" fill="url(#primaryGrad)" />
    
    <!-- Garment Bottom (Flare for Female/Kediyu or Pants for Male) -->
    {'<path d="M 120,160 L 160,160 L 230,300 L 50,300 Z" fill="url(#primaryGrad)" />' if gender == 'Female' or 'Kediyu' in title else '<path d="M 120,160 L 160,160 L 180,300 L 150,300 L 140,210 L 130,300 L 100,300 Z" fill="url(#primaryGrad)" />'}
    
    <!-- Mirror Work Embellishments -->
    <circle cx="140" cy="50" r="7" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.5"/>
    <circle cx="110" cy="70" r="5" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1"/>
    <circle cx="170" cy="70" r="5" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1"/>
    <circle cx="140" cy="110" r="6" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.2"/>
    <circle cx="100" cy="220" r="8" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.5"/>
    <circle cx="140" cy="240" r="9" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.5"/>
    <circle cx="180" cy="220" r="8" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.5"/>
    <circle cx="140" cy="280" r="7" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.5"/>
    <circle cx="75" cy="285" r="6" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.2"/>
    <circle cx="205" cy="285" r="6" fill="url(#mirrorGlow)" stroke="#f59e0b" stroke-width="1.2"/>
    
    <!-- Festive Border Trim -->
    <rect x="50" y="295" width="180" height="8" rx="2" fill="#f59e0b" opacity="0.9"/>
  </g>

  <!-- Tag Pills on Bottom -->
  <g transform="translate(30, 415)">
    <rect width="100" height="26" rx="13" fill="#ffffff" fill-opacity="0.12" stroke="#ffffff" stroke-width="0.5"/>
    <text x="50" y="17" fill="#f8fafc" font-family="Arial, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">{category}</text>
  </g>
  <g transform="translate(140, 415)">
    <rect width="80" height="26" rx="13" fill="#ffffff" fill-opacity="0.12" stroke="#ffffff" stroke-width="0.5"/>
    <text x="40" y="17" fill="#f8fafc" font-family="Arial, sans-serif" font-size="11" font-weight="bold" text-anchor="middle">{gender}</text>
  </g>
  <g transform="translate(230, 415)">
    <rect width="140" height="26" rx="13" fill="#ea580c" fill-opacity="0.3" stroke="#ea580c" stroke-width="0.8"/>
    <text x="70" y="17" fill="#fdba74" font-family="Arial, sans-serif" font-size="10" font-weight="bold" text-anchor="middle">Navratri AI Stylist</text>
  </g>

  <!-- Title Bottom Ribbon -->
  <rect x="20" y="452" width="360" height="36" rx="8" fill="#030712" fill-opacity="0.75" />
  <text x="200" y="475" fill="#f8fafc" font-family="Arial, sans-serif" font-size="12" font-weight="600" text-anchor="middle">{safe_title}</text>
</svg>'''
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(svg_content)

def build_catalog():
    outfits = []
    outfit_id = 1

    # Loop to generate at least 160 realistic, rich records
    for c_idx, color in enumerate(COLORS_PALETTE):
        # Generate Female items
        for f_idx, f_style in enumerate(FEMALE_STYLES):
            b_tier = BUDGET_TIERS[(c_idx + f_idx) % len(BUDGET_TIERS)]
            fabric = f_style['fabrics'][(c_idx + f_idx) % len(f_style['fabrics'])]
            comfort = f_style['comforts'][(c_idx + f_idx) % len(f_style['comforts'])]
            name = f"{color['name']} & {color['secondary']} {f_style['name']}"
            img_rel = f"images/outfits/outfit_{outfit_id}.svg"
            img_abs = os.path.join(BASE_DIR, 'static', 'images', 'outfits', f"outfit_{outfit_id}.svg")
            
            generate_svg_image(img_abs, name, color['hex'], color.get('secondary_hex', '#fbbf24'), 'Female', f_style['category'])

            outfits.append({
                'id': outfit_id,
                'outfit_name': name,
                'gender_compatibility': 'Female',
                'outfit_category': f_style['category'],
                'primary_colour': color['name'],
                'secondary_colour': color['secondary'],
                'compatible_navratri_colours': ", ".join(color['comp']),
                'suitable_navratri_days': color['days'],
                'suitable_events': ", ".join(f_style['events']),
                'suitable_venues': ", ".join(f_style['venues']),
                'min_price': b_tier['min'],
                'max_price': b_tier['max'],
                'fashion_style': f_style['style'],
                'comfort_level': comfort,
                'fabric_type': fabric,
                'embroidery_level': f_style['embroidery'],
                'recommended_accessories': f_style['accessories'],
                'description': f"{f_style['desc']} Styled in festive {color['name'].lower()} with {color['secondary'].lower()} accents.",
                'image_path': img_rel,
                'is_available': 1
            })
            outfit_id += 1

        # Generate Male items
        for m_idx, m_style in enumerate(MALE_STYLES):
            b_tier = BUDGET_TIERS[(c_idx + m_idx + 2) % len(BUDGET_TIERS)]
            fabric = m_style['fabrics'][(c_idx + m_idx) % len(m_style['fabrics'])]
            comfort = m_style['comforts'][(c_idx + m_idx) % len(m_style['comforts'])]
            name = f"{color['name']} & {color['secondary']} {m_style['name']}"
            img_rel = f"images/outfits/outfit_{outfit_id}.svg"
            img_abs = os.path.join(BASE_DIR, 'static', 'images', 'outfits', f"outfit_{outfit_id}.svg")
            
            generate_svg_image(img_abs, name, color['hex'], color.get('secondary_hex', '#fbbf24'), 'Male', m_style['category'])

            outfits.append({
                'id': outfit_id,
                'outfit_name': name,
                'gender_compatibility': 'Male',
                'outfit_category': m_style['category'],
                'primary_colour': color['name'],
                'secondary_colour': color['secondary'],
                'compatible_navratri_colours': ", ".join(color['comp']),
                'suitable_navratri_days': color['days'],
                'suitable_events': ", ".join(m_style['events']),
                'suitable_venues': ", ".join(m_style['venues']),
                'min_price': b_tier['min'],
                'max_price': b_tier['max'],
                'fashion_style': m_style['style'],
                'comfort_level': comfort,
                'fabric_type': fabric,
                'embroidery_level': m_style['embroidery'],
                'recommended_accessories': m_style['accessories'],
                'description': f"{m_style['desc']} Features signature {color['name'].lower()} palette.",
                'image_path': img_rel,
                'is_available': 1
            })
            outfit_id += 1

        # Generate Unisex items
        for u_idx, u_style in enumerate(UNISEX_STYLES):
            b_tier = BUDGET_TIERS[(c_idx + u_idx + 4) % len(BUDGET_TIERS)]
            fabric = u_style['fabrics'][(c_idx + u_idx) % len(u_style['fabrics'])]
            comfort = u_style['comforts'][(c_idx + u_idx) % len(u_style['comforts'])]
            name = f"{color['name']} {u_style['name']}"
            img_rel = f"images/outfits/outfit_{outfit_id}.svg"
            img_abs = os.path.join(BASE_DIR, 'static', 'images', 'outfits', f"outfit_{outfit_id}.svg")
            
            generate_svg_image(img_abs, name, color['hex'], color.get('secondary_hex', '#fbbf24'), 'Unisex', u_style['category'])

            outfits.append({
                'id': outfit_id,
                'outfit_name': name,
                'gender_compatibility': 'Unisex',
                'outfit_category': u_style['category'],
                'primary_colour': color['name'],
                'secondary_colour': color['secondary'],
                'compatible_navratri_colours': ", ".join(color['comp']),
                'suitable_navratri_days': color['days'],
                'suitable_events': ", ".join(u_style['events']),
                'suitable_venues': ", ".join(u_style['venues']),
                'min_price': b_tier['min'],
                'max_price': b_tier['max'],
                'fashion_style': u_style['style'],
                'comfort_level': comfort,
                'fabric_type': fabric,
                'embroidery_level': u_style['embroidery'],
                'recommended_accessories': u_style['accessories'],
                'description': f"{u_style['desc']} Gender-neutral celebratory ensemble.",
                'image_path': img_rel,
                'is_available': 1
            })
            outfit_id += 1

    # Save to CSV
    keys = outfits[0].keys()
    with open(CSV_PATH, 'w', newline='', encoding='utf-8') as f:
        dict_writer = csv.DictWriter(f, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(outfits)

    print(f"Successfully generated {len(outfits)} diverse outfits and saved to {CSV_PATH}")
    return outfits

if __name__ == '__main__':
    build_catalog()
