from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crops.models import CropInfo
from dashboard.models import KnowledgeArticle
from accounts.models import UserProfile

CROPS_DATA = [
    {
        "name": "Rice",
        "scientific_name": "Oryza sativa",
        "category": "cereal",
        "optimal_n": 80, "optimal_p": 48, "optimal_k": 40, "optimal_ph": 6.5,
        "optimal_temp": 24.0, "optimal_humidity": 82.0, "optimal_rainfall": 236.0,
        "growth_duration_days": 130,
        "ideal_soil_type": "Clayey, Alluvial loam with standing water retention",
        "water_requirement": "High (Standing water 5-10 cm during vegetative phase)",
        "description": "Primary staple grain cultivated across tropical river basins. Requires high moisture and warm daytime temperatures.",
        "fertilizer_tips": "Basal: N-P-K 50:50:40 kg/ha with Zinc Sulfate. Apply remaining Nitrogen in two splits at active tillering and panicle initiation.",
        "irrigation_tips": "Continuous shallow flooding till dough stage; drain 10-15 days prior to harvest."
    },
    {
        "name": "Wheat",
        "scientific_name": "Triticum aestivum",
        "category": "cereal",
        "optimal_n": 100, "optimal_p": 55, "optimal_k": 40, "optimal_ph": 6.8,
        "optimal_temp": 18.0, "optimal_humidity": 55.0, "optimal_rainfall": 85.0,
        "growth_duration_days": 125,
        "ideal_soil_type": "Well-drained alluvial, loam, or clayey loam",
        "water_requirement": "Moderate (4-6 critical irrigations)",
        "description": "Leading cool-season rabi cereal. Requires cool growing season and dry bright weather during grain ripening.",
        "fertilizer_tips": "Apply 120:60:40 NPK kg/ha. Apply full P and K at sowing; split Nitrogen at Crown Root Initiation (CRI) and heading.",
        "irrigation_tips": "First irrigation strictly at CRI stage (21 DAS). Additional water at tillering, flowering, and milk stages."
    },
    {
        "name": "Maize",
        "scientific_name": "Zea mays",
        "category": "cereal",
        "optimal_n": 78, "optimal_p": 48, "optimal_k": 20, "optimal_ph": 6.5,
        "optimal_temp": 22.5, "optimal_humidity": 65.0, "optimal_rainfall": 70.0,
        "growth_duration_days": 105,
        "ideal_soil_type": "Deep, fertile, well-drained alluvial or red loams",
        "water_requirement": "Moderate (500 - 650 mm)",
        "description": "The 'Queen of Cereals' with immense yield potential under optimal nutrient and sunshine conditions.",
        "fertilizer_tips": "120:60:40 kg/ha NPK with 10 tonnes Farm Yard Manure prior to sowing.",
        "irrigation_tips": "Tasseling and silking are critical moisture stress periods. Avoid water stagnation."
    },
    {
        "name": "Cotton",
        "scientific_name": "Gossypium hirsutum",
        "category": "cash",
        "optimal_n": 118, "optimal_p": 46, "optimal_k": 20, "optimal_ph": 6.9,
        "optimal_temp": 24.0, "optimal_humidity": 79.0, "optimal_rainfall": 80.0,
        "growth_duration_days": 165,
        "ideal_soil_type": "Deep black cotton soils (regur) with moisture retention",
        "water_requirement": "Medium to High (700 - 1000 mm)",
        "description": "Major commercial fiber crop requiring long frost-free periods and abundant sunshine.",
        "fertilizer_tips": "100:50:50 kg/ha NPK. Apply nitrogen in 3 equal splits: basal, square formation, and boll development.",
        "irrigation_tips": "Drip irrigation gives optimal boll retention without creating surface humidity that invites bollworms."
    },
    {
        "name": "Chickpea",
        "scientific_name": "Cicer arietinum",
        "category": "pulse",
        "optimal_n": 40, "optimal_p": 68, "optimal_k": 80, "optimal_ph": 7.3,
        "optimal_temp": 19.0, "optimal_humidity": 17.0, "optimal_rainfall": 80.0,
        "growth_duration_days": 110,
        "ideal_soil_type": "Moderately heavy black or alluvial soil with good drainage",
        "water_requirement": "Low (250 - 350 mm)",
        "description": "Premier rabi pulse that enriches soil through atmospheric nitrogen fixation.",
        "fertilizer_tips": "20:50:20 kg/ha NPK basal. Inoculate seeds with Rhizobium and PSB bio-inoculants.",
        "irrigation_tips": "One pre-sowing irrigation and one at pod formation. Never flood at peak bloom."
    },
    {
        "name": "Sugarcane",
        "scientific_name": "Saccharum officinarum",
        "category": "cash",
        "optimal_n": 150, "optimal_p": 60, "optimal_k": 90, "optimal_ph": 6.8,
        "optimal_temp": 27.0, "optimal_humidity": 80.0, "optimal_rainfall": 180.0,
        "growth_duration_days": 360,
        "ideal_soil_type": "Deep, well-drained alluvial or heavy clay loam",
        "water_requirement": "Very High (1500 - 2500 mm)",
        "description": "Perennial agro-industrial crop requiring rich nutrient soil and year-round moisture.",
        "fertilizer_tips": "250:115:115 kg/ha NPK. Apply nitrogen in 3 split doses within first 90 days.",
        "irrigation_tips": "Furrow irrigation every 7-10 days in dry summer."
    },
    {
        "name": "Tomato",
        "scientific_name": "Solanum lycopersicum",
        "category": "vegetable",
        "optimal_n": 90, "optimal_p": 60, "optimal_k": 60, "optimal_ph": 6.5,
        "optimal_temp": 23.0, "optimal_humidity": 65.0, "optimal_rainfall": 90.0,
        "growth_duration_days": 110,
        "ideal_soil_type": "Rich loamy soil with high organic matter and sand",
        "water_requirement": "Moderate (Avoid alternate dry and wet cycles)",
        "description": "Popular commercial vegetable crop responsive to fertigation and plastic mulching.",
        "fertilizer_tips": "100:60:60 kg/ha NPK with Calcium Nitrate spray at fruit set.",
        "irrigation_tips": "Drip irrigation with 16mm inline drippers every alternate day."
    },
    {
        "name": "Potato",
        "scientific_name": "Solanum tuberosum",
        "category": "vegetable",
        "optimal_n": 120, "optimal_p": 60, "optimal_k": 100, "optimal_ph": 5.8,
        "optimal_temp": 18.0, "optimal_humidity": 70.0, "optimal_rainfall": 80.0,
        "growth_duration_days": 95,
        "ideal_soil_type": "Loose, friable sandy loam rich in organic matter",
        "water_requirement": "Moderate (500 mm in light, frequent intervals)",
        "description": "Nutrient-dense tuber crop requiring cool nights for optimum tuberization.",
        "fertilizer_tips": "150:80:100 kg/ha NPK. High potassium promotes large starch-rich tubers.",
        "irrigation_tips": "Maintain ridge moisture; withdraw irrigation 10 days before dehaulming."
    },
    {
        "name": "Banana",
        "scientific_name": "Musa acuminata",
        "category": "fruit",
        "optimal_n": 100, "optimal_p": 82, "optimal_k": 50, "optimal_ph": 6.0,
        "optimal_temp": 27.5, "optimal_humidity": 80.0, "optimal_rainfall": 105.0,
        "growth_duration_days": 330,
        "ideal_soil_type": "Deep rich loam with minimum 1 meter effective depth",
        "water_requirement": "High (1200 - 1800 mm)",
        "description": "Heavy consumer of soil potassium and organic nitrogen in tropical climates.",
        "fertilizer_tips": "200g N, 60g P, 300g K per plant applied across 4 split intervals.",
        "irrigation_tips": "Drip irrigation with fertigation gives largest bunch sizes and uniform hands."
    },
    {
        "name": "Apple",
        "scientific_name": "Malus domestica",
        "category": "fruit",
        "optimal_n": 20, "optimal_p": 134, "optimal_k": 200, "optimal_ph": 5.9,
        "optimal_temp": 22.0, "optimal_humidity": 92.0, "optimal_rainfall": 112.0,
        "growth_duration_days": 210,
        "ideal_soil_type": "Well-drained clayey loam in temperate mountain valleys",
        "water_requirement": "Moderate (1000 - 1250 mm)",
        "description": "Premier temperate deciduous fruit requiring 800 - 1200 hours of winter chilling (< 7°C).",
        "fertilizer_tips": "700g N, 350g P2O5, 700g K2O per mature bearing tree annually.",
        "irrigation_tips": "Maintain moisture during fruit swelling and flower bud differentiation."
    }
]

ARTICLES_DATA = [
    {
        "title": "Soil Acidity Reclamation: How Agricultural Lime Unlocks Phosphorus",
        "category": "soil_health",
        "author_name": "Dr. R. K. Sharma (Principal Soil Chemist)",
        "read_time_minutes": 6,
        "summary": "When soil pH falls below 6.0, aluminium and iron ions bind with phosphorus into insoluble complexes. Learn how to calculate liming doses to double nutrient uptake.",
        "content": """Soil acidity (pH < 6.0) is one of the most widespread causes of low crop yields in high-rainfall regions and red laterite soil belts.

### Why Soil Acidity Restricts Crop Yields
1. **Phosphorus Lockup:** At acidic pH, applied phosphate fertilizers react rapidly with free aluminium and iron ions to form insoluble aluminium phosphate, rendering up to 75% of your fertilizer inaccessible to crop roots.
2. **Aluminium Toxicity:** Free Al³⁺ ions stunt root tips, preventing root elongation and turning plants vulnerable to even mild drought.
3. **Suppressed Bacterial Activity:** Beneficial symbiotic bacteria like *Rhizobium* and free-living *Azotobacter* perish in acidic soils, reducing natural nitrogen fixation.

### The Correct Liming Strategy
- **Apply Agricultural Limestone (CaCO3) or Dolomite:** For sandy loam soils, apply 1.5 to 2.5 tonnes/ha. For heavy clay soils, apply 3.0 to 4.5 tonnes/ha.
- **Timing:** Incorporate lime at least 3 to 4 weeks prior to sowing so soil moisture allows the chemical neutralization reaction to proceed.
- **Do not mix with Urea:** Never broadcast lime on the same day as urea or ammonium fertilizers, as the sudden alkaline micro-environment will volatilize nitrogen as ammonia gas."""
    },
    {
        "title": "The 4R Nutrient Stewardship Framework for Sustainable Yields",
        "category": "crop_selection",
        "author_name": "Agronomy Advisory Board",
        "read_time_minutes": 5,
        "summary": "Applying fertilizer according to the 4Rs—Right Source, Right Rate, Right Time, Right Place—maximizes economic returns while protecting groundwater.",
        "content": """The 4R Nutrient Stewardship concept ensures fertilizer applications support farm productivity without degrading soil health or water tables.

### 1. Right Source
Match the fertilizer product with your specific soil chemistry. For instance, in sulfur-deficient soils, Single Super Phosphate (SSP containing 16% P and 11% S) outperforms DAP. Use neem-coated urea to retard rapid nitrification.

### 2. Right Rate
Assess available soil reserves through laboratory testing before purchasing inputs. Blind application of excess nitrogen triggers soft succulent growth that attracts sucking pests like aphids and induces crop lodging under high winds.

### 3. Right Time
Synchronize nutrient supply with crop demand peaks:
- **Basal:** 100% of P and K, plus 30-40% of N at final land preparation.
- **Top Dress 1:** At active tillering / branching (20-30 DAS).
- **Top Dress 2:** At pre-flowering / panicle initiation (50-60 DAS).

### 4. Right Place
Place basal fertilizers 5 cm below and 5 cm to the side of seed furrows to avoid seed scorch while placing nutrients directly in the path of expanding roots."""
    },
    {
        "title": "Integrated Pest Management (IPM) in Solanaceous Crops",
        "category": "pest_disease",
        "author_name": "Dr. Sunita Deshmukh (Plant Pathologist)",
        "read_time_minutes": 7,
        "summary": "A proactive, three-tier strategy combining yellow sticky traps, biological biocontrols, and targeted threshold spraying for tomato, potato, and chilli.",
        "content": """Relying solely on chemical insecticides often breeds chemical resistance and wipes out beneficial predatory insects like ladybird beetles and lacewings. An Integrated Pest Management (IPM) protocol controls pests efficiently at lower cost.

### Cultural Controls
- **Crop Sanitation:** Destroy cull piles and remove volunteer host plants around fields.
- **Trap Cropping:** Plant African Marigold borders around tomato fields; the marigold attracts *Helicoverpa* bollworm moths to lay eggs on marigold flowers instead of tomato fruit.

### Mechanical & Physical Controls
- **Yellow Sticky Traps:** Erect 15 yellow cards/acre at canopy height to capture adult whiteflies and aphids before populations explode.
- **Pheromone Traps:** Use species-specific lures for tomato pinworm (*Tuta absoluta*) and fruit borer.

### Biological Bio-fungicides
- Spray cold-pressed **Neem Oil 1500 ppm @ 3-5 ml/L** with a mild wetting agent.
- Inoculate nursery beds with *Trichoderma viride* to suppress fungal damping-off and root rot."""
    }
]

class Command(BaseCommand):
    help = "Seeds database with comprehensive agricultural crop benchmarks, knowledge articles, and demo farmer user."

    def handle(self, *args, **options):
        self.stdout.write("Seeding Crop Information Catalog...")
        for data in CROPS_DATA:
            crop, created = CropInfo.objects.update_or_create(
                name=data['name'],
                defaults=data
            )
            status = "Created" if created else "Updated"
            self.stdout.write(f"  [{status}] {crop.name}")

        self.stdout.write("\nSeeding Agricultural Knowledge Articles...")
        for a_data in ARTICLES_DATA:
            article, created = KnowledgeArticle.objects.update_or_create(
                title=a_data['title'],
                defaults=a_data
            )
            status = "Created" if created else "Updated"
            self.stdout.write(f"  [{status}] {article.title}")

        self.stdout.write("\nCreating demo farmer and admin accounts...")
        # Create demo farmer
        if not User.objects.filter(username='farmer_demo').exists():
            farmer = User.objects.create_user(
                username='farmer_demo',
                email='farmer@smartcrop.ai',
                password='FarmerPassword123!',
                first_name='Ramesh',
                last_name='Kumar'
            )
            profile, _ = UserProfile.objects.get_or_create(user=farmer)
            profile.farm_location = 'Nagpur, Maharashtra'
            profile.primary_soil_type = 'black'
            profile.farm_size_acres = 5.0
            profile.experience_years = 12
            profile.bio = 'Cultivating cotton, soybean, and seasonal vegetables under drip irrigation.'
            profile.save()
            self.stdout.write(self.style.SUCCESS("  [Created] Demo Farmer: farmer_demo / FarmerPassword123!"))

        # Create admin superuser
        if not User.objects.filter(username='admin').exists():
            admin_user = User.objects.create_superuser(
                username='admin',
                email='admin@smartcrop.ai',
                password='AdminPassword123!'
            )
            self.stdout.write(self.style.SUCCESS("  [Created] Superuser: admin / AdminPassword123!"))

        self.stdout.write(self.style.SUCCESS("\nAgricultural data seeding completed successfully!"))
