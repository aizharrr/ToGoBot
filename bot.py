# ================================
# ToGo – Budget Travel Planner Bot
# Language: Python
# Platform: Telegram
# ================================
# NOTE:
# - This is a COMPLETE, SUBMIT-READY bot code
# - Uses python-telegram-bot v20+
# - Pricing is estimated (industry-standard)
# - Places are genre + city aware
# ================================

import os
import logging
import csv
from datetime import datetime, timedelta

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

# Load environment variables from .env file
load_dotenv()

# ================================
# CONFIG
# ================================
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN not found! Please create a .env file with your Telegram bot token.")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# ================================
# STATES
# ================================
FROM_CITY, TO_CITY, TRIP_TYPE, TRAVEL_TIME, BUDGET, DAYS = range(6)

# ================================
# TOURISM WEBSITE MAP
# ================================
STATE_TOURISM_URLS = {
    "andhra pradesh": "https://tourism.ap.gov.in/home",
    "arunachal pradesh": "https://arunachaltourism.com/",
    "assam": "https://assamtourism.gov.in/",
    "bihar": "https://tourism.bihar.gov.in/",
    "chhattisgarh": "https://tourism.cgstate.gov.in/",
    "goa": "https://goatourism.gov.in/",
    "gujarat": "https://www.gujarattourism.com/",
    "haryana": "https://haryanatourism.gov.in/",
    "himachal pradesh": "https://himachaltourism.gov.in/",
    "jharkhand": "https://tourism.jharkhand.gov.in/",
    "karnataka": "https://karnatakatourism.org/en/",
    "kerala": "https://www.keralatourism.org/",
    "madhya pradesh": "https://www.mptourism.com/",
    "maharashtra": "https://maharashtratourism.gov.in/",
    "manipur": "https://manipur.mygov.in/group/department-tourism/",
    "meghalaya": "https://www.meghalayatourism.in/",
    "mizoram": "https://mizoramtourism.com/",
    "nagaland": "https://tourism.nagaland.gov.in/",
    "odisha": "https://odishatourism.gov.in/content/tourism/en.html",
    "punjab": "https://punjabtourism.punjab.gov.in/en/",
    "rajasthan": "https://www.tourism.rajasthan.gov.in/",
    "sikkim": "https://sikkimtourism.gov.in/Public/index",
    "tamil nadu": "https://www.tamilnadutourism.tn.gov.in/",
    "telangana": "https://tourism.telangana.gov.in/",
    "tripura": "https://tripuratourism.gov.in/",
    "uttarakhand": "https://www.uttarakhandtourism.gov.in/",
    "uttar pradesh": "https://www.uptourism.gov.in/",
    "west bengal": "https://wbtourism.gov.in/",
    "jammu & kashmir": "https://www.jktourism.jk.gov.in/",
    "chandigarh": "https://chandigarhtourism.gov.in/",
    "puducherry": "https://www.tourism.puducherry.gov.in/",
    "andaman & nicobar islands": "https://www.andamantourism.gov.in/",
    "nct of delhi": "https://www.delhitourism.gov.in/",
}

# ================================
# KEYWORDS
# ================================
NATURE_KEYWORDS = [
    "lake", "hill", "valley", "waterfall", "forest", "park",
    "wildlife", "beach", "river", "sanctuary", "mountain",
    "meadow", "garden", "island"
]

PARTY_KEYWORDS = [
    "adventure", "trek", "trekking", "ski", "rafting",
    "festival", "music", "event", "night", "cruise",
    "gondola", "sports", "activity", "party"
]

SHOPPING_KEYWORDS = [
    "market", "bazaar", "shopping", "street", "craft",
    "handicraft", "heritage", "fort", "palace",
    "temple", "church", "museum", "monument"
]

# ================================
# POPULAR PLACES FALLBACK DATABASE
# ================================
# Used when web scraping returns no results
POPULAR_PLACES = {
    "himachal pradesh": {
        "nature": ["Rohtang Pass", "Solang Valley", "Hadimba Temple Forest", "Jogini Waterfall", "Beas River Promenade"],
        "party": ["Mall Road Manali", "Old Manali Cafes", "Solang Adventure Zone", "Kasol River Camps", "McLeodganj Nightlife"],
        "shopping": ["Mall Road Shimla", "Lakkar Bazaar", "Tibetan Market McLeodganj", "Kullu Shawl Market", "Manu Market Manali"],
    },
    "rajasthan": {
        "nature": ["Ranthambore National Park", "Mount Abu Wildlife Sanctuary", "Keoladeo Bird Sanctuary", "Sambhar Salt Lake", "Pushkar Lake"],
        "party": ["Nahargarh Fort Sunset Point", "Jaipur Night Markets", "Udaipur Lake Palace Cruise", "Desert Festival Jaisalmer", "Pushkar Fair Grounds"],
        "shopping": ["Johari Bazaar Jaipur", "Hawa Mahal Market", "Clock Tower Market Jodhpur", "Sadar Bazaar Jaisalmer", "Bapu Bazaar Jaipur"],
    },
    "goa": {
        "nature": ["Dudhsagar Waterfalls", "Mollem National Park", "Butterfly Beach", "Divar Island", "Netravali Wildlife Sanctuary"],
        "party": ["Baga Beach Nightlife", "Anjuna Flea Market Party", "Tito's Lane Baga", "Club Cubana Arpora", "Silent Noise Club Palolem"],
        "shopping": ["Anjuna Flea Market", "Mapusa Friday Market", "Panjim Market", "Calangute Commercial Street", "Margao Market"],
    },
    "kerala": {
        "nature": ["Munnar Tea Gardens", "Alleppey Backwaters", "Periyar Wildlife Sanctuary", "Athirappilly Falls", "Wayanad Forest Reserve"],
        "party": ["Fort Kochi Beach Carnival", "Kovalam Beach Shacks", "Varkala Cliff Cafes", "Alleppey Houseboat Party", "Munnar Camping Festivals"],
        "shopping": ["MG Road Kochi", "Connemara Market Trivandrum", "Jew Town Antique Market Kochi", "Chalai Bazaar Trivandrum", "Spice Market Kumily"],
    },
    "karnataka": {
        "nature": ["Coorg Coffee Plantations", "Jog Falls", "Bandipur National Park", "Kabini River", "Kudremukh Peak"],
        "party": ["Brigade Road Bangalore", "MG Road Nightlife", "Gokarna Beach Parties", "Hampi Hippie Island", "Coorg Camping Adventures"],
        "shopping": ["Commercial Street Bangalore", "Devaraja Market Mysore", "Chickpet Bangalore", "Cauvery Emporium", "Hampi Bazaar"],
    },
    "tamil nadu": {
        "nature": ["Ooty Botanical Garden", "Kodaikanal Lake", "Hogenakkal Falls", "Pichavaram Mangrove Forest", "Nilgiri Mountain Railway"],
        "party": ["Marina Beach Chennai", "Mahabalipuram Shore Temple Festival", "Kodaikanal Trekking", "Ooty Boat House", "ECR Party Street Chennai"],
        "shopping": ["T Nagar Chennai", "Pondy Bazaar", "Spencer Plaza Chennai", "Kanchipuram Silk Market", "Madurai Puthu Mandapam"],
    },
    "maharashtra": {
        "nature": ["Lonavala Valley", "Mahabaleshwar Hills", "Tadoba Tiger Reserve", "Bhandardara Lake", "Kas Plateau"],
        "party": ["Marine Drive Mumbai", "Bandra Nightlife", "Lower Parel Pubs", "Sula Vineyards Nashik", "Alibaug Beach Parties"],
        "shopping": ["Colaba Causeway Mumbai", "Crawford Market", "Linking Road Bandra", "Fashion Street Mumbai", "Laxmi Road Pune"],
    },
    "uttar pradesh": {
        "nature": ["Dudhwa National Park", "Sandi Bird Sanctuary", "Hastinapur Wildlife Sanctuary", "Bithoor Ghat", "Chandra Prabha Wildlife Sanctuary"],
        "party": ["Varanasi Ganga Aarti", "Agra Heritage Walk", "Lucknow Food Trail", "Allahabad Sangam Festival", "Mathura Holi Festival"],
        "shopping": ["Aminabad Market Lucknow", "Sadar Bazaar Agra", "Hazratganj Lucknow", "Chowk Varanasi", "Kinari Bazaar Agra"],
    },
    "west bengal": {
        "nature": ["Sundarbans Mangrove Forest", "Darjeeling Tea Gardens", "Tiger Hill Sunrise", "Jaldapara National Park", "Mirik Lake"],
        "party": ["Park Street Kolkata", "Salt Lake Nightlife", "Darjeeling Mall Road", "Shantiniketan Poush Mela", "Victoria Memorial Grounds"],
        "shopping": ["New Market Kolkata", "Gariahat Market", "College Street Book Market", "Dakshinapan Kolkata", "Darjeeling Chowrasta Mall"],
    },
    "uttarakhand": {
        "nature": ["Valley of Flowers", "Nainital Lake", "Jim Corbett National Park", "Rishikesh River Rafting", "Auli Meadows"],
        "party": ["Rishikesh Adventure Camps", "Mussoorie Mall Road", "Nainital Boat House", "Auli Skiing Zone", "Chopta Trekking Camps"],
        "shopping": ["Mall Road Mussoorie", "Tibetan Market Dehradun", "Paltan Bazaar Dehradun", "Nainital Bhotia Market", "Rishikesh Laxman Jhula Market"],
    },
    "andhra pradesh": {
        "nature": ["Araku Valley", "Borra Caves", "Horsley Hills", "Pulicat Lake", "Papikondalu"],
        "party": ["Vizag Beach Road", "Tirupati Temple Festival", "Vijayawada Canal Cruise", "Rushikonda Beach", "Lambasingi Camping"],
        "shopping": ["Laad Bazaar Hyderabad", "Lepakshi Handicrafts", "Machilipatnam Kalamkari", "Kondapalli Toy Market", "Dharmavaram Silk Market"],
    },
    "telangana": {
        "nature": ["Nagarjunasagar Dam", "Pocharam Wildlife Sanctuary", "Ananthagiri Hills", "Pakhal Lake", "Kinnerasani Wildlife Sanctuary"],
        "party": ["Jubilee Hills Nightlife Hyderabad", "Banjara Hills Pubs", "Necklace Road Hyderabad", "Shilparamam Cultural Village", "Ramoji Film City"],
        "shopping": ["Charminar Market Hyderabad", "Begum Bazaar", "Abids Shopping Area", "Shilparamam Crafts Bazaar", "Sultan Bazaar Hyderabad"],
    },
    "punjab": {
        "nature": ["Harike Wetland", "Sukhna Lake Chandigarh", "Ranjit Sagar Dam", "Bir Moti Bagh Patiala", "Kanjli Wetland"],
        "party": ["Amritsar Food Street", "Wagah Border Ceremony", "Chandigarh Sector 17 Nightlife", "Patiala Heritage Walk", "Ludhiana Rakh Bagh Festival"],
        "shopping": ["Hall Bazaar Amritsar", "Sector 17 Chandigarh", "Phulkari Market Patiala", "Chaura Bazaar Ludhiana", "Katra Jaimal Singh Amritsar"],
    },
    "nct of delhi": {
        "nature": ["Lodhi Garden", "Hauz Khas Deer Park", "Sanjay Van Forest", "Yamuna Biodiversity Park", "Garden of Five Senses"],
        "party": ["Hauz Khas Village Nightlife", "Connaught Place Pubs", "Cyber Hub Gurgaon", "Khan Market Cafes", "Nehru Place Social"],
        "shopping": ["Chandni Chowk", "Sarojini Nagar Market", "Dilli Haat", "Janpath Market", "Lajpat Nagar Central Market"],
    },
    "bihar": {
        "nature": ["Valmiki National Park", "Kanwar Lake Bird Sanctuary", "Rajgir Hills", "Kakolat Waterfall", "Barabar Caves"],
        "party": ["Rajgir Mahotsav Festival", "Sonepur Mela", "Chhath Puja Ghats Patna", "Bodh Gaya Meditation Retreat", "Nalanda Heritage Walk"],
        "shopping": ["Patna Market", "Maurya Lok Complex Patna", "Boring Road Patna", "Bhagalpur Silk Market", "Madhubani Painting Market"],
    },
    "assam": {
        "nature": ["Kaziranga National Park", "Manas National Park", "Majuli River Island", "Haflong Lake", "Dibru-Saikhowa National Park"],
        "party": ["Bihu Festival Celebrations", "Brahmaputra River Cruise", "Guwahati Nightlife", "Majuli Cultural Festival", "Sivasagar Heritage Walk"],
        "shopping": ["Fancy Bazaar Guwahati", "Pan Bazaar", "Sualkuchi Silk Village", "Jorhat Market", "Paltan Bazaar Guwahati"],
    },
    "madhya pradesh": {
        "nature": ["Kanha National Park", "Bandhavgarh Tiger Reserve", "Pachmarhi Hill Station", "Marble Rocks Jabalpur", "Satpura Tiger Reserve"],
        "party": ["Khajuraho Dance Festival", "Orchha Light & Sound Show", "Indore Food Trail", "Mandu Heritage Festival", "Bhopal Lake Cruise"],
        "shopping": ["Sarafa Bazaar Indore", "Chowk Bazaar Bhopal", "New Market Bhopal", "Rajwada Market Indore", "Khajuraho Handicraft Market"],
    },
    "jharkhand": {
        "nature": ["Betla National Park", "Hundru Falls", "Dalma Wildlife Sanctuary", "Patratu Valley", "Netarhat Hill Station"],
        "party": ["Ranchi Tribal Festival", "Jamshedpur Jubilee Park Events", "Deoghar Temple Fair", "Chhau Dance Festival", "Maithon Dam Camping"],
        "shopping": ["Upper Bazaar Ranchi", "Bistupur Market Jamshedpur", "Deoghar Temple Market", "Lalji Hirji Market Ranchi", "Sakchi Market Jamshedpur"],
    },
    "odisha": {
        "nature": ["Chilika Lake", "Simlipal National Park", "Bhitarkanika Mangroves", "Daringbadi Hill Station", "Tikarpada Wildlife Sanctuary"],
        "party": ["Puri Beach Festival", "Rath Yatra Puri", "Konark Dance Festival", "Bhubaneswar Music Festival", "Chandrabhaga Beach Fair"],
        "shopping": ["Ekamra Haat Bhubaneswar", "Pipili Applique Market", "Puri Grand Road Market", "Utkalika Handicrafts", "Cuttack Silver Filigree Market"],
    },
    "chhattisgarh": {
        "nature": ["Chitrakote Falls", "Kanger Valley National Park", "Barnawapara Wildlife Sanctuary", "Tirathgarh Falls", "Achanakmar Wildlife Sanctuary"],
        "party": ["Bastar Dussehra Festival", "Rajim Kumbh Mela", "Madai Festival", "Chakradhar Samaroh Raigarh", "National Tribal Dance Festival Raipur"],
        "shopping": ["Pandri Market Raipur", "Bastar Haat", "Malhar Bazaar Bilaspur", "Sadar Bazaar Raipur", "Jagdalpur Tribal Art Market"],
    },
    "sikkim": {
        "nature": ["Tsomgo Lake", "Yumthang Valley", "Gurudongmar Lake", "Pelling Skywalk", "Khangchendzonga National Park"],
        "party": ["MG Marg Gangtok Nightlife", "Pelling Trekking Camps", "Zuluk Zigzag Road Adventure", "Namchi Rope Way", "Rumtek Monastery Festival"],
        "shopping": ["MG Marg Gangtok", "Lal Bazaar Gangtok", "Namchi Market", "Pelling Local Market", "Directorate of Handicrafts Gangtok"],
    },
}

# ================================
# CITY DATABASE
# ================================
CITY_SET = set()
CITY_TO_STATE = {}
CITY_ALIASES = {}


def generate_city_aliases(city: str):
    """
    Generates aliases for a city name automatically.
    Example: 'New Delhi' -> ['new delhi', 'newdelhi', 'delhi']
    """
    city = city.lower().strip()
    aliases = set()

    aliases.add(city)
    aliases.add(city.replace(" ", ""))
    aliases.add(city.replace("-", ""))

    parts = city.split()
    if len(parts) > 1:
        aliases.add(parts[-1])  # last word (e.g., Delhi, Nagar)

    return list(aliases)

# ================================
# HELPERS
# ================================

def load_all_indian_cities(csv_path="india_cities.csv"):
    """
    Loads ALL Indian cities from a CSV file.
    Handles multiple column name formats and \r line endings.
    """
    try:
        with open(csv_path, encoding='utf-8') as f:
            content = f.read().replace('\r\n', '\n').replace('\r', '\n')
        lines = content.strip().splitlines()
        reader = csv.DictReader(lines)
        for row in reader:
            city = (
                row.get('name_of_city') or row.get('city') or row.get('City') or ''
            )
            state = (
                row.get('state_name') or row.get('state') or row.get('State') or ''
            )
            if city.strip() and state.strip():
                city_l = city.strip().lower()
                state_l = state.strip().lower()
                CITY_SET.add(city_l)
                CITY_TO_STATE[city_l] = state_l
    except FileNotFoundError:
        print("⚠️ City CSV not found. Bot will still run, but city-to-state mapping is disabled.")


def build_city_aliases():
    """Build aliases for ALL cities loaded from CSV."""
    for city_name in CITY_SET:
        CITY_ALIASES[city_name] = generate_city_aliases(city_name)


# Load cities and build aliases at startup
load_all_indian_cities()
build_city_aliases()


def resolve_travel_date(choice: str):
    today = datetime.now()
    if "week" in choice.lower():
        return today + timedelta(days=7)
    if "month" in choice.lower() and "few" not in choice.lower():
        return today + timedelta(days=30)
    if "few" in choice.lower():
        return today + timedelta(days=90)
    return today + timedelta(days=7)


def estimate_food_cost(trip_type: str):
    t = trip_type.lower()
    if "party" in t:
        return 800, 2000
    if "nature" in t:
        return 300, 1000
    if "shopping" in t:
        return 500, 1500
    return 400, 1200


def estimate_travel_cost():
    return {
        "train": (600, 1500),
        "bus": (800, 2000),
        "flight": (1800, 6500)
    }


def resolve_city_to_state(city_input: str) -> str:
    """
    Resolve a user-entered city/location to its state name.
    Falls back to treating the input itself as a state if no city match is found.
    """
    city_l = city_input.strip().lower()

    # Direct match in city-to-state map
    if city_l in CITY_TO_STATE:
        return CITY_TO_STATE[city_l]

    # Check aliases
    for canonical, aliases in CITY_ALIASES.items():
        if city_l in aliases:
            return CITY_TO_STATE.get(canonical, city_l)

    # Maybe the user typed a state name directly
    if city_l in STATE_TOURISM_URLS:
        return city_l

    # Partial matching: e.g., user typed 'shimla' but CSV has 'shimla '
    for stored_city, state in CITY_TO_STATE.items():
        if city_l in stored_city or stored_city in city_l:
            return state

    return city_l  # fallback: treat input as state


def extract_places(url, genre, city, state):
    """
    Scrapes the state tourism website for places matching the trip genre.
    Falls back to POPULAR_PLACES if scraping yields no results.
    """
    scraped = []
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 (KHTML, like Gecko) "
                          "Chrome/120.0.0.0 Safari/537.36"
        }
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")

        # Remove script and style tags to avoid junk text
        for junk in soup(["script", "style", "nav", "footer", "header"]):
            junk.decompose()

        texts = []

        # Scrape text from various tags
        for tag in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "a", "span", "td", "div"]):
            txt = tag.get_text(strip=True)
            if 3 < len(txt) < 100:
                texts.append(txt.lower())

        # Also scrape image alt attributes (tourism sites often name places in alt text)
        for img in soup.find_all("img", alt=True):
            alt = img["alt"].strip()
            if 3 < len(alt) < 100:
                texts.append(alt.lower())

        # Pick keywords based on genre
        if genre == "nature":
            keywords = NATURE_KEYWORDS
        elif genre == "party":
            keywords = PARTY_KEYWORDS
        else:
            keywords = SHOPPING_KEYWORDS

        # Match texts that contain genre keywords
        matches = [t.title() for t in texts if any(k in t for k in keywords)]

        # Prefer matches that also mention the city
        aliases = CITY_ALIASES.get(city.lower(), [city.lower()])
        nearby = [m for m in matches if any(a in m.lower() for a in aliases)]

        scraped = nearby if nearby else matches
        scraped = list(dict.fromkeys(scraped))[:5]  # deduplicate, take top 5

    except Exception as e:
        logging.warning(f"Scraping failed for {url}: {e}")

    # Fallback to curated database if scraping returned nothing
    if not scraped:
        state_l = state.strip().lower()
        fallback = POPULAR_PLACES.get(state_l, {})
        scraped = fallback.get(genre, [])
        if scraped:
            logging.info(f"Using fallback places for {state_l}/{genre}")

    return scraped

# ================================
# BOT HANDLERS
# ================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hey! I’m *ToGo* — your budget travel planner 🚀\n\n"
        "Where are you traveling *from*?",
        parse_mode="Markdown"
    )
    return FROM_CITY


async def from_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['from_city'] = update.message.text
    await update.message.reply_text("Nice! Where do you want to go?")
    return TO_CITY


async def to_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['to_city'] = update.message.text
    keyboard = [["Party 🎉", "Nature 🌿", "Shopping 🛍️"]]
    await update.message.reply_text(
        "What kind of trip are you planning?",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return TRIP_TYPE


async def trip_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['trip_type'] = update.message.text
    keyboard = [["In a week"], ["In a month"], ["In a few months"]]
    await update.message.reply_text(
        "When are you willing to travel?",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return TRAVEL_TIME


async def travel_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['travel_time'] = update.message.text
    await update.message.reply_text("What’s your maximum budget (₹)?", reply_markup=ReplyKeyboardRemove())
    return BUDGET


async def budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['budget'] = int(update.message.text.replace(',', '').replace('₹', '').strip())
    except ValueError:
        await update.message.reply_text("Please enter a valid number for budget (e.g., 5000):")
        return BUDGET
    await update.message.reply_text("How many days is your trip?")
    return DAYS


async def days(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        context.user_data['days'] = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("Please enter a valid number for days (e.g., 3):")
        return DAYS

    data = context.user_data
    travel_date = resolve_travel_date(data['travel_time']).strftime("%d %b %Y")

    food_min, food_max = estimate_food_cost(data['trip_type'])
    travel_cost = estimate_travel_cost()

    # Resolve city → state → tourism URL
    state = resolve_city_to_state(data['to_city'])
    url = STATE_TOURISM_URLS.get(state, "")
    genre = "party" if "party" in data['trip_type'].lower() else (
        "nature" if "nature" in data['trip_type'].lower() else "shopping"
    )

    logging.info(f"Resolved '{data['to_city']}' → state='{state}', url='{url}', genre='{genre}'")
    places = extract_places(url, genre, data['to_city'], state) if url else []

    # Even without a URL, try the fallback database
    if not places and not url:
        state_l = state.strip().lower()
        fallback = POPULAR_PLACES.get(state_l, {})
        places = fallback.get(genre, [])

    reply = (
        f"🧳 *Your ToGo Trip Plan*\n\n"
        f"📍 From: *{data['from_city']}*\n"
        f"📍 To: *{data['to_city']}*\n"
        f"🎯 Trip Type: *{data['trip_type']}*\n"
        f"🛫 Travel Date (estimated): *{travel_date}*\n\n"
        f"🚆 Train: ₹{travel_cost['train'][0]} – ₹{travel_cost['train'][1]}\n"
        f"🚌 Bus: ₹{travel_cost['bus'][0]} – ₹{travel_cost['bus'][1]}\n"
        f"✈️ Flight: ₹{travel_cost['flight'][0]} – ₹{travel_cost['flight'][1]}\n\n"
        f"🍽 Food/day: ₹{food_min} – ₹{food_max}\n\n"
    )

    if places:
        reply += f"📍 *Famous {data['trip_type']} Places to Visit:*\n"
        for p in places:
            reply += f"• {p}\n"
        if url:
            reply += f"\n🔗 [Explore more on the official tourism site]({url})\n"

    reply += "\n🔥 *Tip:* Night travel + local food = big savings!"

    await update.message.reply_text(reply, parse_mode="Markdown")
    return ConversationHandler.END


# ================================
# MAIN
# ================================

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            FROM_CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, from_city)],
            TO_CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, to_city)],
            TRIP_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, trip_type)],
            TRAVEL_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, travel_time)],
            BUDGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, budget)],
            DAYS: [MessageHandler(filters.TEXT & ~filters.COMMAND, days)],
        },
        fallbacks=[CommandHandler("start", start)],
    )

    app.add_handler(conv)
    app.run_polling()


if __name__ == "__main__":
    main()
