"""
Agronomic knowledge base for PlantVillage disease labels, Crop Recommendation guidance,
and transparent rule-based Soil Health Analysis.
"""

from typing import Any


def parse_plantvillage_label(raw_label: str) -> tuple[str, str, bool]:
    """
    Parse a PlantVillage class label (e.g. 'Tomato___Late_blight') into
    (plant_name, disease_name, is_healthy).
    """
    if "___" in raw_label:
        plant_raw, cond_raw = raw_label.split("___", 1)
    else:
        plant_raw, cond_raw = raw_label, "Unknown"

    plant_name = plant_raw.replace("_", " ").replace(",", "").strip()
    plant_name = plant_name.replace("(including sour)", "").strip()
    cond_clean = cond_raw.replace("_", " ").strip()
    is_healthy = cond_clean.lower() == "healthy"
    disease_name = "Healthy" if is_healthy else cond_clean
    return plant_name, disease_name, is_healthy


DISEASE_KNOWLEDGE: dict[str, dict[str, list[str]]] = {
    "healthy": {
        "symptoms": ["No visible disease lesions, spots, or mold growth detected on foliage."],
        "management": ["Continue regular irrigation, balanced fertilization, and periodic field scouting."],
        "prevention": [
            "Maintain proper plant spacing for airflow.",
            "Avoid overhead watering late in the evening.",
            "Sanitize pruning tools between plants.",
        ],
    },
    "apple scab": {
        "symptoms": [
            "Olive-green to dark brown velvety spots on leaves and fruit.",
            "Premature leaf yellowing and defoliation in severe infections.",
        ],
        "management": [
            "Prune infected shoots to improve canopy air circulation.",
            "Remove and destroy fallen infected leaves to reduce fungal inoculum.",
            "Consult local extension guidance for protective fungicide timing.",
        ],
        "prevention": [
            "Plant scab-resistant apple cultivars.",
            "Apply dormant-season orchard sanitation.",
        ],
    },
    "black rot": {
        "symptoms": [
            "Purple-bordered brown lesions ('frog-eye' leaf spots) on foliage.",
            "Dark sunken rot on fruit or cankers on branches.",
        ],
        "management": [
            "Prune out dead wood, cankers, and mummified fruit.",
            "Dispose of infected plant debris away from the orchard/vineyard.",
        ],
        "prevention": [
            "Maintain balanced nutrition and avoid bark/fruit wounding.",
            "Ensure good canopy drainage and sunlight penetration.",
        ],
    },
    "cedar apple rust": {
        "symptoms": [
            "Bright yellow-orange spots on upper leaf surfaces.",
            "Tube-like spore structures on the underside of leaves.",
        ],
        "management": [
            "Remove nearby juniper/cedar galls if feasible.",
            "Remove severely infected leaves during early stages.",
        ],
        "prevention": [
            "Select rust-resistant apple varieties.",
            "Avoid planting apples directly adjacent to red cedar trees.",
        ],
    },
    "powdery mildew": {
        "symptoms": [
            "White, powdery fungal coating on upper leaf surfaces, stems, or buds.",
            "Curling, distortion, or stunting of young leaves.",
        ],
        "management": [
            "Prune overcrowded branches to lower canopy humidity.",
            "Consider sulfur or potassium bicarbonate sprays per local label instructions.",
        ],
        "prevention": [
            "Avoid excess nitrogen fertilization that promotes dense, tender growth.",
            "Choose mildew-resistant varieties and ensure full sun exposure.",
        ],
    },
    "cercospora leaf spot": {
        "symptoms": [
            "Gray to tan rectangular or circular spots with dark borders on leaves.",
            "Lower leaves turn yellow and senesce early.",
        ],
        "management": [
            "Remove heavily infected lower leaves where practical.",
            "Rotate out of susceptible host crops.",
        ],
        "prevention": [
            "Use certified disease-free seed and resistant hybrids.",
            "Incorporate or remove crop residue after harvest.",
        ],
    },
    "common rust": {
        "symptoms": [
            "Small, elongated cinnamon-brown pustules scattered on both leaf surfaces.",
            "Pustules rupture to release powdery rust-colored spores.",
        ],
        "management": [
            "Monitor disease progression; early-planted crops often escape severe yield loss.",
            "Consult an agronomist if pustules spread rapidly before tasseling.",
        ],
        "prevention": [
            "Plant rust-resistant maize/corn hybrids.",
            "Maintain balanced potassium levels to strengthen leaf tissue.",
        ],
    },
    "northern leaf blight": {
        "symptoms": [
            "Long, elliptical grayish-green to tan 'cigar-shaped' lesions on leaves.",
            "Lesions may coalesce, blighting large areas of foliage.",
        ],
        "management": [
            "Scout fields regularly around silking.",
            "Consult local extension services on threshold-based fungicide application.",
        ],
        "prevention": [
            "Rotate corn with non-host crops (e.g., soybean or legumes).",
            "Select hybrids with strong Northern Leaf Blight resistance.",
        ],
    },
    "esca": {
        "symptoms": [
            "Interveinal 'tiger-stripe' yellowing or reddening on grape leaves.",
            "Dark spotting on berries and internal wood streaking.",
        ],
        "management": [
            "Prune out dead cordons during dry weather and protect large pruning wounds.",
            "Mark affected vines for targeted trunk renewal or removal.",
        ],
        "prevention": [
            "Avoid pruning during wet, rainy periods.",
            "Disinfect pruning shears between vines.",
        ],
    },
    "leaf blight": {
        "symptoms": [
            "Irregular brown to reddish-brown necrotic patches starting at leaf margins.",
            "Premature leaf drop under warm, humid conditions.",
        ],
        "management": [
            "Improve canopy airflow through shoot thinning.",
            "Remove infected foliage and debris after harvest.",
        ],
        "prevention": [
            "Avoid overhead irrigation; water at the root zone.",
            "Use clean planting material and balanced fertilization.",
        ],
    },
    "haunglongbing": {
        "symptoms": [
            "Asymmetrical blotchy mottling on leaves (unlike symmetric nutrient deficiency).",
            "Misshapen, bitter fruit with aborted seeds and twig dieback.",
        ],
        "management": [
            "Report suspected Huanglongbing (Citrus Greening) to local agricultural authorities.",
            "Control Asian citrus psyllid vectors and remove confirmed infected trees to protect neighbors.",
        ],
        "prevention": [
            "Plant only certified disease-free nursery stock.",
            "Monitor and manage psyllid populations continuously.",
        ],
    },
    "bacterial spot": {
        "symptoms": [
            "Small water-soaked spots on leaves that turn dark brown/black with yellow halos.",
            "Raised scabby lesions on fruits and stems.",
        ],
        "management": [
            "Avoid working in fields while foliage is wet to prevent bacterial spread.",
            "Remove severely infected plants and consider copper-based bactericides per local guidelines.",
        ],
        "prevention": [
            "Use hot-water-treated or pathogen-free seeds and transplants.",
            "Rotate away from solanaceous crops for 2-3 years.",
        ],
    },
    "early blight": {
        "symptoms": [
            "Dark brown lesions with concentric 'target-board' rings on older lower leaves.",
            "Yellowing around spots leading to lower leaf drop.",
        ],
        "management": [
            "Remove infected lower leaves and mulch soil to prevent rain splash.",
            "Ensure adequate nitrogen and potassium nutrition.",
        ],
        "prevention": [
            "Practice 3-year crop rotation with non-solanaceous crops.",
            "Use drip irrigation instead of overhead sprinklers.",
        ],
    },
    "late blight": {
        "symptoms": [
            "Large, irregular water-soaked dark green to brown lesions on leaves and stems.",
            "White cottony mold growth on leaf undersides during cool, wet weather.",
        ],
        "management": [
            "Act promptly: remove and bag infected plants; do not compost them.",
            "Consult local extension officers immediately for targeted blight control.",
        ],
        "prevention": [
            "Plant certified blight-free seed tubers/transplants and resistant varieties.",
            "Avoid excessive canopy moisture and destroy volunteer potato/tomato plants.",
        ],
    },
    "leaf mold": {
        "symptoms": [
            "Pale green to yellow spots on upper leaf surfaces.",
            "Olive-green to grayish-purple velvety mold on the corresponding leaf underside.",
        ],
        "management": [
            "Increase greenhouse/tunnel ventilation and reduce relative humidity below 85%.",
            "Prune lower leaves to improve air movement.",
        ],
        "prevention": [
            "Water early in the day so foliage dries quickly.",
            "Choose leaf-mold-resistant tomato cultivars.",
        ],
    },
    "septoria leaf spot": {
        "symptoms": [
            "Numerous small circular spots with dark brown margins and gray centers.",
            "Tiny black fruiting bodies visible inside spot centers; rapid lower-leaf yellowing.",
        ],
        "management": [
            "Strip off affected lower leaves and apply clean organic mulch.",
            "Keep foliage dry and avoid splashing soil onto leaves.",
        ],
        "prevention": [
            "Stake and prune plants for airflow.",
            "Rotate crops and clean up all plant debris at season end.",
        ],
    },
    "spider mites": {
        "symptoms": [
            "Fine yellow stippling (pinpoint dots) on upper leaf surfaces.",
            "Fine webbing on leaf undersides; leaves turn bronze and dry out in hot weather.",
        ],
        "management": [
            "Rinse foliage undersides with water or apply insecticidal soap/neem oil.",
            "Conserve natural predators such as predatory mites and ladybugs.",
        ],
        "prevention": [
            "Avoid drought stress and dusty field conditions.",
            "Inspect leaf undersides weekly during hot, dry spells.",
        ],
    },
    "target spot": {
        "symptoms": [
            "Brown circular lesions with subtle concentric rings on leaves and stems.",
            "Center of older lesions may crack or drop out.",
        ],
        "management": [
            "Remove severely affected lower foliage and improve airflow.",
            "Avoid prolonged leaf wetness.",
        ],
        "prevention": [
            "Rotate crops and space plants adequately.",
            "Manage weeds that can harbor the pathogen.",
        ],
    },
    "mosaic virus": {
        "symptoms": [
            "Mottled light-green and dark-green mosaic patterns on leaves.",
            "Leaf curling, distortion, and overall plant stunting.",
        ],
        "management": [
            "There is no chemical cure for plant viruses; remove and destroy infected plants.",
            "Wash hands and tools with soap/milk/disinfectant before handling healthy plants.",
        ],
        "prevention": [
            "Plant virus-resistant varieties and control aphid/whitefly vectors.",
            "Avoid tobacco use before handling susceptible crops like tomato or pepper.",
        ],
    },
    "yellow leaf curl virus": {
        "symptoms": [
            "Upward curling and yellowing of leaf margins, especially on young shoots.",
            "Severe stunting and reduced flower/fruit set.",
        ],
        "management": [
            "Rogue out (remove) infected plants early to limit whitefly transmission.",
            "Use yellow sticky traps and insect-proof netting in nurseries.",
        ],
        "prevention": [
            "Grow TYLCV-resistant tomato varieties.",
            "Control silverleaf whitefly populations from the seedling stage.",
        ],
    },
    "leaf scorch": {
        "symptoms": [
            "Irregular dark purple to reddish-brown blotches on strawberry leaves.",
            "Leaves appear scorched and dry up when spots coalesce.",
        ],
        "management": [
            "Remove old infected leaves after harvest.",
            "Ensure good bed drainage and avoid dense overcrowding.",
        ],
        "prevention": [
            "Plant certified disease-free strawberry runners.",
            "Use drip irrigation and straw mulch.",
        ],
    },
}


def get_disease_guidance(disease_name: str, is_healthy: bool) -> dict[str, list[str]]:
    """Return symptoms, management practices, and prevention tips for a detected condition."""
    if is_healthy:
        return DISEASE_KNOWLEDGE["healthy"]

    key = disease_name.lower()
    for pattern, info in DISEASE_KNOWLEDGE.items():
        if pattern != "healthy" and pattern in key:
            return info

    return {
        "symptoms": [f"Visual anomalies consistent with {disease_name} on leaf tissue."],
        "management": [
            "Isolate affected plant parts where practical and avoid overhead watering.",
            "Consult a local agricultural extension officer for targeted treatment.",
        ],
        "prevention": [
            "Use certified disease-free seeds/planting material.",
            "Practice crop rotation and maintain proper plant spacing.",
        ],
    }


CROP_GUIDANCE: dict[str, dict[str, Any]] = {
    "rice": {
        "conditions": {"temperature": "20-35°C", "humidity": "70-90%", "ph": "5.5-7.0", "rainfall": "150-300 mm"},
        "guidance": [
            "Maintain 2-5 cm standing water during vegetative growth and drain before harvest.",
            "Split nitrogen application across basal, tillering, and panicle initiation stages.",
        ],
    },
    "maize": {
        "conditions": {"temperature": "18-27°C", "humidity": "50-75%", "ph": "5.8-7.0", "rainfall": "60-110 mm"},
        "guidance": [
            "Ensure well-drained loamy soil; avoid waterlogging during seedling emergence.",
            "Side-dress nitrogen at knee-high stage for optimal cob development.",
        ],
    },
    "chickpea": {
        "conditions": {"temperature": "15-25°C", "humidity": "30-60%", "ph": "6.0-7.5", "rainfall": "40-80 mm"},
        "guidance": [
            "Inoculate seeds with Rhizobium culture to boost natural nitrogen fixation.",
            "Avoid excess irrigation during flowering to prevent vegetative overgrowth.",
        ],
    },
    "kidneybeans": {
        "conditions": {"temperature": "15-25°C", "humidity": "20-60%", "ph": "5.5-6.5", "rainfall": "60-120 mm"},
        "guidance": [
            "Plant in well-drained soil after frost risk passes.",
            "Provide moderate moisture during pod filling without saturating roots.",
        ],
    },
    "pigeonpeas": {
        "conditions": {"temperature": "20-35°C", "humidity": "40-70%", "ph": "5.5-7.0", "rainfall": "60-150 mm"},
        "guidance": [
            "Well suited for rainfed systems; deep roots tolerate moderate dry spells.",
            "Avoid waterlogging, which increases wilt susceptibility.",
        ],
    },
    "mothbeans": {
        "conditions": {"temperature": "24-35°C", "humidity": "30-60%", "ph": "6.0-7.5", "rainfall": "30-70 mm"},
        "guidance": [
            "Drought-hardy legume ideal for arid and semi-arid sandy soils.",
            "Minimal nitrogen needed; focus on phosphorus at sowing.",
        ],
    },
    "mungbean": {
        "conditions": {"temperature": "25-35°C", "humidity": "60-85%", "ph": "6.2-7.2", "rainfall": "40-80 mm"},
        "guidance": [
            "Short-duration crop (60-75 days) great for crop rotation.",
            "Ensure good drainage and harvest pods promptly when mature.",
        ],
    },
    "blackgram": {
        "conditions": {"temperature": "25-35°C", "humidity": "60-80%", "ph": "6.0-7.5", "rainfall": "60-100 mm"},
        "guidance": [
            "Thrives in warm, humid conditions with well-drained loamy soil.",
            "Keep fields weed-free during the first 30 days.",
        ],
    },
    "lentil": {
        "conditions": {"temperature": "18-28°C", "humidity": "40-70%", "ph": "6.0-7.5", "rainfall": "35-65 mm"},
        "guidance": [
            "Cool-season legume; avoid heavy clay soils prone to standing water.",
            "Apply starter phosphorus and sulfur for better pod filling.",
        ],
    },
    "pomegranate": {
        "conditions": {"temperature": "22-35°C", "humidity": "30-60%", "ph": "6.0-7.5", "rainfall": "50-100 mm"},
        "guidance": [
            "Drip irrigation helps regulate moisture and prevents fruit cracking.",
            "Prune regularly to maintain an open multi-stem canopy.",
        ],
    },
    "banana": {
        "conditions": {"temperature": "25-32°C", "humidity": "75-90%", "ph": "6.0-7.5", "rainfall": "100-200 mm"},
        "guidance": [
            "High potassium and organic matter feeder; mulch heavily around the base.",
            "Protect plantations from strong winds and ensure good drainage.",
        ],
    },
    "mango": {
        "conditions": {"temperature": "24-35°C", "humidity": "45-70%", "ph": "5.5-7.5", "rainfall": "80-150 mm"},
        "guidance": [
            "Dry weather during flowering improves pollination and fruit set.",
            "Apply balanced NPK after harvest and before pre-bloom flush.",
        ],
    },
    "grapes": {
        "conditions": {"temperature": "15-30°C", "humidity": "50-75%", "ph": "6.0-7.0", "rainfall": "50-100 mm"},
        "guidance": [
            "Train vines on trellises for sunlight exposure and disease reduction.",
            "Manage canopy humidity carefully during berry ripening.",
        ],
    },
    "watermelon": {
        "conditions": {"temperature": "24-32°C", "humidity": "60-80%", "ph": "6.0-7.0", "rainfall": "40-70 mm"},
        "guidance": [
            "Prefers warm sandy-loam soils with good drainage.",
            "Reduce irrigation slightly as fruits mature to improve sweetness.",
        ],
    },
    "muskmelon": {
        "conditions": {"temperature": "24-32°C", "humidity": "60-80%", "ph": "6.0-7.0", "rainfall": "25-50 mm"},
        "guidance": [
            "Grow on raised beds with plastic or organic mulch to keep fruit clean.",
            "Ensure bee activity during flowering for uniform fruit set.",
        ],
    },
    "apple": {
        "conditions": {"temperature": "15-24°C", "humidity": "60-85%", "ph": "5.8-6.8", "rainfall": "100-150 mm"},
        "guidance": [
            "Requires winter chilling hours for proper bud break and flowering.",
            "Maintain orchard floor sanitation and annual winter pruning.",
        ],
    },
    "orange": {
        "conditions": {"temperature": "18-30°C", "humidity": "60-80%", "ph": "5.5-7.0", "rainfall": "100-140 mm"},
        "guidance": [
            "Monitor micronutrients (zinc, iron, boron) in alkaline soils.",
            "Provide consistent moisture during fruit enlargement.",
        ],
    },
    "papaya": {
        "conditions": {"temperature": "22-33°C", "humidity": "65-85%", "ph": "6.0-7.0", "rainfall": "100-200 mm"},
        "guidance": [
            "Extremely sensitive to waterlogging; plant on raised mounds.",
            "Ensure balanced nutrition for continuous flowering and fruiting.",
        ],
    },
    "coconut": {
        "conditions": {"temperature": "25-32°C", "humidity": "75-95%", "ph": "5.5-7.5", "rainfall": "150-250 mm"},
        "guidance": [
            "Apply organic manure and potash regularly for nut yield.",
            "Conserve soil moisture around basins using coconut husk mulch.",
        ],
    },
    "cotton": {
        "conditions": {"temperature": "22-32°C", "humidity": "55-80%", "ph": "6.0-7.8", "rainfall": "60-110 mm"},
        "guidance": [
            "Deep black cotton or loamy soils support strong taproot growth.",
            "Scout regularly for bollworms and sucking pests during squaring.",
        ],
    },
    "jute": {
        "conditions": {"temperature": "24-34°C", "humidity": "75-90%", "ph": "6.0-7.5", "rainfall": "150-220 mm"},
        "guidance": [
            "Thrives in warm, humid alluvial plains with high rainfall.",
            "Harvest at small-pod stage for highest fiber quality.",
        ],
    },
    "coffee": {
        "conditions": {"temperature": "18-26°C", "humidity": "60-85%", "ph": "5.5-6.5", "rainfall": "130-220 mm"},
        "guidance": [
            "Grow under partial shade on well-drained hill slopes.",
            "Maintain soil organic matter with compost and leaf litter.",
        ],
    },
}


def get_crop_guidance(crop_name: str) -> dict[str, Any]:
    key = crop_name.strip().lower()
    if key in CROP_GUIDANCE:
        return CROP_GUIDANCE[key]
    return {
        "conditions": {"note": "Standard agronomic conditions for this crop"},
        "guidance": [
            f"Verify local seed variety recommendations for {crop_name}.",
            "Conduct a local soil test before finalizing fertilizer dosages.",
        ],
    }


def analyze_soil_rule_based(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    ph: float,
    moisture: float | None = None,
    soil_type: str | None = None,
) -> dict[str, Any]:
    """
    Transparent agronomic rule-based soil health evaluation.
    Uses standard NPK & pH thresholds (ICAR/FAO-aligned ranges for kg/ha)
    rather than pretending an ML model was trained on unlabeled data.
    """
    def classify_nutrient(val: float, low: float, high: float) -> str:
        if val < low:
            return "Low"
        if val <= high:
            return "Optimal"
        return "High"

    n_status = classify_nutrient(nitrogen, 40.0, 100.0)
    p_status = classify_nutrient(phosphorus, 25.0, 65.0)
    k_status = classify_nutrient(potassium, 30.0, 80.0)

    # pH interpretation
    if ph < 5.5:
        ph_interp = "Strongly Acidic (pH < 5.5)"
        ph_score = 55.0
    elif ph < 6.0:
        ph_interp = "Moderately Acidic (pH 5.5–6.0)"
        ph_score = 78.0
    elif ph <= 7.5:
        ph_interp = "Neutral to Optimal (pH 6.0–7.5)"
        ph_score = 100.0
    elif ph <= 8.2:
        ph_interp = "Moderately Alkaline (pH 7.5–8.2)"
        ph_score = 75.0
    else:
        ph_interp = "Strongly Alkaline (pH > 8.2)"
        ph_score = 50.0

    def nutrient_points(status: str) -> float:
        return {"Optimal": 100.0, "High": 82.0, "Low": 45.0}[status]

    fertility_score = round(
        0.30 * nutrient_points(n_status)
        + 0.25 * nutrient_points(p_status)
        + 0.25 * nutrient_points(k_status)
        + 0.20 * ph_score,
        1,
    )

    if fertility_score >= 82:
        fertility_status = "High Fertility"
    elif fertility_score >= 62:
        fertility_status = "Moderate Fertility"
    else:
        fertility_status = "Low Fertility (Needs Amendment)"

    deficiencies: list[str] = []
    recommendations: list[str] = []

    if n_status == "Low":
        deficiencies.append("Nitrogen (N) Deficiency")
        recommendations.append(
            "Incorporate compost/vermicompost, green manure, or split urea/ammonium sulfate applications."
        )
    elif n_status == "High":
        recommendations.append(
            "Nitrogen is elevated — reduce synthetic N top-dressing to avoid excessive leafy growth and lodging."
        )

    if p_status == "Low":
        deficiencies.append("Phosphorus (P) Deficiency")
        recommendations.append(
            "Apply rock phosphate, bone meal, or DAP near the root zone at sowing; maintain organic matter."
        )

    if k_status == "Low":
        deficiencies.append("Potassium (K) Deficiency")
        recommendations.append(
            "Supplement with Muriate of Potash (MOP), wood ash, or potassium sulfate to improve disease resilience."
        )

    if ph < 5.8:
        deficiencies.append("Acidic Soil Stress")
        recommendations.append(
            "Apply agricultural lime (calcium carbonate) based on a buffer-pH test to raise soil pH toward 6.2–6.8."
        )
    elif ph > 7.8:
        deficiencies.append("Alkaline Soil Stress")
        recommendations.append(
            "Incorporate gypsum, elemental sulfur, or acidic organic compost to lower pH and unlock micronutrients."
        )

    if moisture is not None:
        if moisture < 20:
            recommendations.append("Soil moisture is low (<20%) — schedule irrigation before planting or fertilizer application.")
        elif moisture > 75:
            recommendations.append("Soil moisture is high (>75%) — improve field drainage to prevent root rot and nutrient leaching.")

    if soil_type:
        st = soil_type.lower()
        if "sandy" in st:
            recommendations.append("Sandy soil leaches nutrients quickly — apply organic mulch and split fertilizer doses.")
        elif "clay" in st:
            recommendations.append("Clay soil retains water — incorporate organic matter/gypsum to improve aeration and drainage.")

    if not recommendations:
        recommendations.append("Soil nutrient levels and pH are well balanced. Maintain fertility with seasonal crop rotation and compost.")

    # Suitable crops based on pH & NPK
    suitable_crops: list[str] = []
    if 5.5 <= ph <= 7.0:
        suitable_crops.extend(["Rice", "Maize", "Potato", "Coffee"])
    if 6.0 <= ph <= 7.5:
        suitable_crops.extend(["Wheat", "Chickpea", "Tomato", "Banana", "Cotton"])
    if ph > 7.5:
        suitable_crops.extend(["Barley", "Sorghum", "Cotton", "Pomegranate"])
    if ph < 5.5:
        suitable_crops.extend(["Tea", "Blueberry", "Pineapple", "Cassava"])

    # Deduplicate while preserving order
    suitable_crops = list(dict.fromkeys(suitable_crops))[:6]

    return {
        "fertility_status": fertility_status,
        "fertility_score": fertility_score,
        "ph_interpretation": ph_interp,
        "nutrient_status": {
            "nitrogen": {"value": nitrogen, "unit": "kg/ha", "status": n_status, "optimal_range": "40–100 kg/ha"},
            "phosphorus": {"value": phosphorus, "unit": "kg/ha", "status": p_status, "optimal_range": "25–65 kg/ha"},
            "potassium": {"value": potassium, "unit": "kg/ha", "status": k_status, "optimal_range": "30–80 kg/ha"},
        },
        "deficiencies": deficiencies,
        "suitable_crops": suitable_crops,
        "recommendations": recommendations,
        "analysis_method": "agronomic_rule_based",
    }
