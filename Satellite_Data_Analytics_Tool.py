import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(page_title="Satellite Data Analytics Tool", page_icon="🛰️", layout="wide")

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0078D4 0%, #1E3A8A 50%, #0F172A 100%);
        background-attachment: fixed;
    }
    .main .block-container {
        background: rgba(15, 15, 45, 0.6);
        backdrop-filter: blur(10px);
        border-radius: 15px;
        padding: 2rem;
        border: 1px solid rgba(100, 150, 255, 0.3);
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(10, 10, 40, 0.95), rgba(20, 20, 60, 0.95));
        border-right: 2px solid rgba(100, 150, 255, 0.4);
    }
    [data-testid="stSidebar"] * { color: #E0E0FF !important; }
    h1, h2, h3, h4, h5, h6 { color: #FFFFFF !important; text-shadow: 0 0 10px rgba(100, 150, 255, 0.5); }
    p, label, span, div { color: #E0E0FF !important; }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: 2px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    .stButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6); }
    .stAlert { background: rgba(30, 30, 70, 0.8) !important; border: 1px solid rgba(100, 150, 255, 0.4); border-radius: 10px; backdrop-filter: blur(5px); }
    .dataframe { background: rgba(20, 20, 50, 0.8) !important; border-radius: 10px; }
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        background: rgba(30, 30, 70, 0.8) !important;
        color: white !important;
        border: 1px solid rgba(100, 150, 255, 0.4);
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('''
<div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%); 
            padding: 30px; border-radius: 15px; text-align: center; margin-bottom: 30px;
            border: 2px solid rgba(100, 150, 255, 0.5); box-shadow: 0 8px 32px rgba(102, 126, 234, 0.4);">
    <h1 style="color: #FFFFFF; margin: 0; font-size: 48px; text-shadow: 0 0 20px rgba(100, 150, 255, 0.8);">
        🛰️ INTERACTIVE SATELLITE DATA ANALYTICS TOOL
    </h1>
    <p style="color: #B0B0FF; font-size: 18px; margin-top: 10px; text-shadow: 0 0 10px rgba(100, 150, 255, 0.5);">
        Advanced Satellite Data Prediction & Visualization Platform
    </p>
</div>
''', unsafe_allow_html=True)

# ── Offline locations database (500+ places, tight 0.15° match radius) ────────
POPULAR_LOCATIONS = {
    # ── INDIA: Tamil Nadu – Major Cities ──────────────────────────────────────
    "Chennai, Tamil Nadu, India": (13.0827, 80.2707),
    "Coimbatore, Tamil Nadu, India": (11.0168, 76.9558),
    "Madurai, Tamil Nadu, India": (9.9252, 78.1198),
    "Trichy, Tamil Nadu, India": (10.7905, 78.7047),
    "Salem, Tamil Nadu, India": (11.6643, 78.1460),
    "Tirunelveli, Tamil Nadu, India": (8.7139, 77.7567),
    "Thoothukudi (Tuticorin), Tamil Nadu, India": (8.7642, 78.1348),
    "Erode, Tamil Nadu, India": (11.3410, 77.7172),
    "Vellore, Tamil Nadu, India": (12.9165, 79.1325),
    "Thanjavur, Tamil Nadu, India": (10.7870, 79.1378),
    "Dindigul, Tamil Nadu, India": (10.3673, 77.9803),
    "Kanyakumari, Tamil Nadu, India": (8.0883, 77.5385),
    "Tiruppur, Tamil Nadu, India": (11.1075, 77.3398),
    "Nagercoil, Tamil Nadu, India": (8.1833, 77.4119),
    "Kumbakonam, Tamil Nadu, India": (10.9602, 79.3845),
    "Cuddalore, Tamil Nadu, India": (11.7480, 79.7714),
    "Rajapalayam, Tamil Nadu, India": (9.4525, 77.5551),
    "Sivakasi, Tamil Nadu, India": (9.4533, 77.7965),
    "Virudhunagar, Tamil Nadu, India": (9.5800, 77.9624),
    "Karur, Tamil Nadu, India": (10.9601, 78.0766),
    "Namakkal, Tamil Nadu, India": (11.2189, 78.1674),
    "Pudukkottai, Tamil Nadu, India": (10.3833, 78.8001),
    "Aruppukottai, Tamil Nadu, India": (9.5100, 78.0900),
    "Kovilpatti, Tamil Nadu, India": (9.1730, 77.8680),
    "Palayamkottai, Tamil Nadu, India": (8.7129, 77.7562),
    "Vallioor, Tamil Nadu, India": (8.3813, 77.6165),
    "Sankarankovil, Tamil Nadu, India": (9.1700, 77.5500),
    "Tenkasi, Tamil Nadu, India": (8.9597, 77.3152),
    "Ambasamudram, Tamil Nadu, India": (8.7133, 77.4587),
    "Cheranmahadevi, Tamil Nadu, India": (8.6820, 77.5890),
    "Nanguneri, Tamil Nadu, India": (8.4858, 77.6555),
    "Thisayanvilai, Tamil Nadu, India": (8.5167, 77.9833),
    "Nazareth, Thoothukudi, Tamil Nadu, India": (8.5652, 77.9643),
    "Kayalpatnam, Tamil Nadu, India": (8.5669, 78.1168),
    "Tiruchendur, Tamil Nadu, India": (8.4930, 78.1204),
    "Srivaikuntam, Tamil Nadu, India": (8.6280, 78.0003),
    "Ettayapuram, Tamil Nadu, India": (9.0762, 78.0068),
    "Sattur, Tamil Nadu, India": (9.3590, 77.9110),
    "Sivaganga, Tamil Nadu, India": (9.8476, 78.4806),
    "Karaikudi, Tamil Nadu, India": (10.0752, 78.7720),
    "Devakottai, Tamil Nadu, India": (9.9456, 78.8248),
    "Paramakudi, Tamil Nadu, India": (9.5184, 78.5898),
    "Ramanathapuram, Tamil Nadu, India": (9.3762, 78.8309),
    "Rameswaram, Tamil Nadu, India": (9.2876, 79.3129),
    "Mandapam, Tamil Nadu, India": (9.2820, 79.1326),
    "Tambaram, Tamil Nadu, India": (12.9249, 80.1000),
    "Chengalpattu, Tamil Nadu, India": (12.6920, 79.9760),
    "Kanchipuram, Tamil Nadu, India": (12.8333, 79.7000),
    "Arakkonam, Tamil Nadu, India": (13.0836, 79.6706),
    "Ranipet, Tamil Nadu, India": (12.9227, 79.3320),
    "Tiruvannamalai, Tamil Nadu, India": (12.2253, 79.0747),
    "Villupuram, Tamil Nadu, India": (11.9393, 79.4933),
    "Tindivanam, Tamil Nadu, India": (12.2344, 79.6563),
    "Pondicherry, India": (11.9139, 79.8145),
    "Neyveli, Tamil Nadu, India": (11.5986, 79.4911),
    "Chidambaram, Tamil Nadu, India": (11.3990, 79.6936),
    "Mayiladuthurai, Tamil Nadu, India": (11.1035, 79.6530),
    "Nagapattinam, Tamil Nadu, India": (10.7672, 79.8449),
    "Vedaranyam, Tamil Nadu, India": (10.3756, 79.8495),
    "Papanasam, Tamil Nadu, India": (10.9290, 79.2670),
    "Pattukottai, Tamil Nadu, India": (10.4341, 79.3186),
    "Aranthangi, Tamil Nadu, India": (10.1726, 78.9866),
    "Tiruvadanai, Tamil Nadu, India": (9.7634, 78.9611),
    "Mudukulathur, Tamil Nadu, India": (9.3380, 78.5073),
    "Tiruvallur, Tamil Nadu, India": (13.1429, 79.9088),
    "Hosur, Tamil Nadu, India": (12.7409, 77.8253),
    "Krishnagiri, Tamil Nadu, India": (12.5186, 78.2137),
    "Dharmapuri, Tamil Nadu, India": (12.1281, 78.1580),
    "Gobichettipalayam, Tamil Nadu, India": (11.4528, 77.3599),
    "Bhavani, Tamil Nadu, India": (11.4429, 77.6815),
    "Perundurai, Tamil Nadu, India": (11.2695, 77.5862),
    "Rasipuram, Tamil Nadu, India": (11.4612, 78.1793),
    "Tiruchengode, Tamil Nadu, India": (11.3868, 77.8955),
    "Mettur, Tamil Nadu, India": (11.7868, 77.8004),
    "Ooty (Udhagamandalam), Tamil Nadu, India": (11.4102, 76.6950),
    "Coonoor, Tamil Nadu, India": (11.3530, 76.7959),
    "Pollachi, Tamil Nadu, India": (10.6547, 77.0076),
    "Palani, Tamil Nadu, India": (10.4494, 77.5254),
    "Udumalaipettai, Tamil Nadu, India": (10.5853, 77.2490),
    "Dharapuram, Tamil Nadu, India": (10.7327, 77.5108),
    "Manapad, Tamil Nadu, India": (8.4244, 78.0893),
    "Idinthakarai, Tamil Nadu, India": (8.3667, 77.7667),
    "Agastheeswaram, Tamil Nadu, India": (8.1817, 77.3775),
    "Alwarthirunagari, Tamil Nadu, India": (8.6667, 78.0000),
    "Watrap, Tamil Nadu, India": (9.5200, 77.5700),
    "Ottapidaram, Tamil Nadu, India": (8.6880, 77.9970),
    # ── INDIA: Kerala ─────────────────────────────────────────────────────────
    "Kochi, Kerala, India": (9.9312, 76.2673),
    "Thiruvananthapuram, Kerala, India": (8.5241, 76.9366),
    "Kozhikode, Kerala, India": (11.2588, 75.7804),
    "Thrissur, Kerala, India": (10.5276, 76.2144),
    "Kollam, Kerala, India": (8.8932, 76.6141),
    "Kannur, Kerala, India": (11.8745, 75.3704),
    "Alappuzha, Kerala, India": (9.4981, 76.3388),
    "Palakkad, Kerala, India": (10.7867, 76.6548),
    "Malappuram, Kerala, India": (11.0510, 76.0711),
    "Kottayam, Kerala, India": (9.5916, 76.5222),
    "Pathanamthitta, Kerala, India": (9.2648, 76.7870),
    "Munnar, Kerala, India": (10.0892, 77.0595),
    "Ponnani, Kerala, India": (10.7712, 75.9229),
    "Guruvayur, Kerala, India": (10.5933, 76.0417),
    "Nedumangad, Kerala, India": (8.6067, 77.0064),
    "Varkala, Kerala, India": (8.7379, 76.7163),
    "Neyyattinkara, Kerala, India": (8.3993, 77.0876),
    # ── INDIA: Karnataka ──────────────────────────────────────────────────────
    "Bangalore, Karnataka, India": (12.9716, 77.5946),
    "Mysore, Karnataka, India": (12.2958, 76.6394),
    "Hubli, Karnataka, India": (15.3647, 75.1240),
    "Mangalore, Karnataka, India": (12.9141, 74.8560),
    "Belgaum, Karnataka, India": (15.8497, 74.4977),
    "Davanagere, Karnataka, India": (14.4644, 75.9218),
    "Bellary, Karnataka, India": (15.1394, 76.9214),
    "Bijapur, Karnataka, India": (16.8302, 75.7100),
    "Shimoga, Karnataka, India": (13.9299, 75.5681),
    "Tumkur, Karnataka, India": (13.3379, 77.1173),
    "Udupi, Karnataka, India": (13.3409, 74.7421),
    "Hassan, Karnataka, India": (13.0072, 76.0962),
    "Mandya, Karnataka, India": (12.5218, 76.8951),
    "Kolar, Karnataka, India": (13.1333, 78.1333),
    "Raichur, Karnataka, India": (16.2120, 77.3439),
    "Gulbarga, Karnataka, India": (17.3297, 76.8343),
    "Chitradurga, Karnataka, India": (14.2226, 76.3980),
    "Hospet, Karnataka, India": (15.2689, 76.3870),
    "Chikkamagaluru, Karnataka, India": (13.3153, 75.7754),
    # ── INDIA: Andhra Pradesh & Telangana ─────────────────────────────────────
    "Hyderabad, Telangana, India": (17.3850, 78.4867),
    "Visakhapatnam, Andhra Pradesh, India": (17.6869, 83.2185),
    "Vijayawada, Andhra Pradesh, India": (16.5062, 80.6480),
    "Guntur, Andhra Pradesh, India": (16.3067, 80.4365),
    "Warangal, Telangana, India": (17.9784, 79.5941),
    "Tirupati, Andhra Pradesh, India": (13.6288, 79.4192),
    "Kakinada, Andhra Pradesh, India": (16.9891, 82.2475),
    "Rajahmundry, Andhra Pradesh, India": (17.0005, 81.8040),
    "Nellore, Andhra Pradesh, India": (14.4426, 79.9865),
    "Kurnool, Andhra Pradesh, India": (15.8281, 78.0373),
    "Kadapa, Andhra Pradesh, India": (14.4673, 78.8242),
    "Anantapur, Andhra Pradesh, India": (14.6819, 77.6006),
    "Nizamabad, Telangana, India": (18.6725, 78.0941),
    "Karimnagar, Telangana, India": (18.4386, 79.1288),
    "Khammam, Telangana, India": (17.2473, 80.1514),
    # ── INDIA: Other Major Cities ──────────────────────────────────────────────
    "New Delhi, Delhi, India": (28.6139, 77.2090),
    "Mumbai, Maharashtra, India": (19.0760, 72.8777),
    "Pune, Maharashtra, India": (18.5204, 73.8567),
    "Nagpur, Maharashtra, India": (21.1458, 79.0882),
    "Nashik, Maharashtra, India": (19.9975, 73.7898),
    "Aurangabad, Maharashtra, India": (19.8762, 75.3433),
    "Solapur, Maharashtra, India": (17.6868, 75.9064),
    "Thane, Maharashtra, India": (19.2183, 72.9781),
    "Kolkata, West Bengal, India": (22.5726, 88.3639),
    "Ahmedabad, Gujarat, India": (23.0225, 72.5714),
    "Surat, Gujarat, India": (21.1702, 72.8311),
    "Vadodara, Gujarat, India": (22.3072, 73.1812),
    "Rajkot, Gujarat, India": (22.3039, 70.8022),
    "Jaipur, Rajasthan, India": (26.9124, 75.7873),
    "Jodhpur, Rajasthan, India": (26.2389, 73.0243),
    "Udaipur, Rajasthan, India": (24.5854, 73.7125),
    "Lucknow, Uttar Pradesh, India": (26.8467, 80.9462),
    "Agra, Uttar Pradesh, India": (27.1767, 78.0081),
    "Kanpur, Uttar Pradesh, India": (26.4499, 80.3319),
    "Varanasi, Uttar Pradesh, India": (25.3176, 82.9739),
    "Allahabad, Uttar Pradesh, India": (25.4358, 81.8464),
    "Meerut, Uttar Pradesh, India": (28.9845, 77.7064),
    "Noida, Uttar Pradesh, India": (28.5355, 77.3910),
    "Gurgaon, Haryana, India": (28.4595, 77.0266),
    "Faridabad, Haryana, India": (28.4089, 77.3178),
    "Patna, Bihar, India": (25.5941, 85.1376),
    "Gaya, Bihar, India": (24.7955, 85.0002),
    "Bhopal, Madhya Pradesh, India": (23.2599, 77.4126),
    "Indore, Madhya Pradesh, India": (22.7196, 75.8577),
    "Jabalpur, Madhya Pradesh, India": (23.1815, 79.9864),
    "Gwalior, Madhya Pradesh, India": (26.2183, 78.1828),
    "Raipur, Chhattisgarh, India": (21.2514, 81.6296),
    "Bhubaneswar, Odisha, India": (20.2961, 85.8245),
    "Cuttack, Odisha, India": (20.4625, 85.8830),
    "Puri, Odisha, India": (19.8135, 85.8312),
    "Chandigarh, India": (30.7333, 76.7794),
    "Amritsar, Punjab, India": (31.6340, 74.8723),
    "Ludhiana, Punjab, India": (30.9010, 75.8573),
    "Dehradun, Uttarakhand, India": (30.3165, 78.0322),
    "Shimla, Himachal Pradesh, India": (31.1048, 77.1734),
    "Srinagar, Jammu & Kashmir, India": (34.0837, 74.7973),
    "Jammu, Jammu & Kashmir, India": (32.7266, 74.8570),
    "Leh, Ladakh, India": (34.1526, 77.5771),
    "Ranchi, Jharkhand, India": (23.3441, 85.3096),
    "Jamshedpur, Jharkhand, India": (22.8046, 86.2029),
    "Guwahati, Assam, India": (26.1445, 91.7362),
    "Imphal, Manipur, India": (24.8170, 93.9368),
    "Shillong, Meghalaya, India": (25.5788, 91.8933),
    "Aizawl, Mizoram, India": (23.7307, 92.7173),
    "Kohima, Nagaland, India": (25.6751, 94.1086),
    "Agartala, Tripura, India": (23.8315, 91.2868),
    "Gangtok, Sikkim, India": (27.3314, 88.6138),
    "Port Blair, Andaman & Nicobar, India": (11.6234, 92.7265),
    "Panaji, Goa, India": (15.4909, 73.8278),
    # ── AFGHANISTAN ───────────────────────────────────────────────────────────
    "Kabul, Afghanistan": (34.5553, 69.2075),
    "Kandahar, Afghanistan": (31.6289, 65.7372),
    "Herat, Afghanistan": (34.3529, 62.2040),
    "Mazar-i-Sharif, Afghanistan": (36.7069, 67.1107),
    "Jalalabad, Afghanistan": (34.4415, 70.4360),
    "Kunduz, Afghanistan": (36.7286, 68.8681),
    "Ghazni, Afghanistan": (33.5538, 68.4168),
    "Lashkargah, Afghanistan": (31.5936, 64.3706),
    "Bamyan, Afghanistan": (34.8210, 67.8260),
    "Farah, Afghanistan": (32.3741, 62.1126),
    "Zaranj, Afghanistan": (30.9590, 61.8620),
    "Taloqan, Afghanistan": (36.7360, 69.5360),
    "Khost, Afghanistan": (33.3338, 69.9226),
    "Gardez, Afghanistan": (33.5973, 69.2261),
    "Baghlan, Afghanistan": (36.1302, 68.7045),
    "Sheberghan, Afghanistan": (36.6650, 65.7530),
    "Aybak, Afghanistan": (36.2659, 68.0122),
    # ── PAKISTAN ──────────────────────────────────────────────────────────────
    "Karachi, Pakistan": (24.8607, 67.0011),
    "Lahore, Pakistan": (31.5204, 74.3587),
    "Faisalabad, Pakistan": (31.4504, 73.1350),
    "Rawalpindi, Pakistan": (33.6007, 73.0679),
    "Islamabad, Pakistan": (33.6844, 73.0479),
    "Gujranwala, Pakistan": (32.1877, 74.1945),
    "Peshawar, Pakistan": (34.0151, 71.5249),
    "Quetta, Pakistan": (30.1798, 66.9750),
    "Multan, Pakistan": (30.1575, 71.5249),
    "Hyderabad, Sindh, Pakistan": (25.3960, 68.3578),
    "Sialkot, Pakistan": (32.4945, 74.5229),
    "Bahawalpur, Pakistan": (29.3956, 71.6836),
    "Sukkur, Pakistan": (27.7052, 68.8574),
    "Abbottabad, Pakistan": (34.1463, 73.2117),
    "Muzaffarabad, Pakistan": (34.3700, 73.4711),
    # ── SRI LANKA ─────────────────────────────────────────────────────────────
    "Colombo, Sri Lanka": (6.9271, 79.8612),
    "Kandy, Sri Lanka": (7.2906, 80.6337),
    "Jaffna, Sri Lanka": (9.6615, 80.0255),
    "Galle, Sri Lanka": (6.0535, 80.2210),
    "Negombo, Sri Lanka": (7.2083, 79.8358),
    "Batticaloa, Sri Lanka": (7.7170, 81.7000),
    "Trincomalee, Sri Lanka": (8.5874, 81.2152),
    "Anuradhapura, Sri Lanka": (8.3114, 80.4037),
    "Nuwara Eliya, Sri Lanka": (6.9497, 80.7891),
    # ── BANGLADESH ────────────────────────────────────────────────────────────
    "Dhaka, Bangladesh": (23.8103, 90.4125),
    "Chittagong, Bangladesh": (22.3569, 91.7832),
    "Sylhet, Bangladesh": (24.8949, 91.8687),
    "Khulna, Bangladesh": (22.8456, 89.5403),
    "Rajshahi, Bangladesh": (24.3745, 88.6042),
    "Comilla, Bangladesh": (23.4607, 91.1809),
    "Barisal, Bangladesh": (22.7010, 90.3535),
    "Rangpur, Bangladesh": (25.7439, 89.2752),
    # ── NEPAL ─────────────────────────────────────────────────────────────────
    "Kathmandu, Nepal": (27.7172, 85.3240),
    "Pokhara, Nepal": (28.2096, 83.9856),
    "Lalitpur, Nepal": (27.6644, 85.3188),
    "Biratnagar, Nepal": (26.4831, 87.2833),
    "Birgunj, Nepal": (27.0094, 84.8778),
    "Lumbini, Nepal": (27.4833, 83.2750),
    # ── MYANMAR ───────────────────────────────────────────────────────────────
    "Yangon, Myanmar": (16.8661, 96.1951),
    "Mandalay, Myanmar": (21.9588, 96.0891),
    "Naypyidaw, Myanmar": (19.7633, 96.0785),
    "Mawlamyine, Myanmar": (16.4909, 97.6253),
    # ── SOUTHEAST ASIA ────────────────────────────────────────────────────────
    "Bangkok, Thailand": (13.7563, 100.5018),
    "Chiang Mai, Thailand": (18.7883, 98.9853),
    "Phuket, Thailand": (7.9519, 98.3381),
    "Pattaya, Thailand": (12.9274, 100.8762),
    "Hat Yai, Thailand": (7.0086, 100.4747),
    "Hanoi, Vietnam": (21.0285, 105.8542),
    "Ho Chi Minh City, Vietnam": (10.8231, 106.6297),
    "Da Nang, Vietnam": (16.0544, 108.2022),
    "Hue, Vietnam": (16.4637, 107.5909),
    "Can Tho, Vietnam": (10.0452, 105.7469),
    "Jakarta, Indonesia": (-6.2088, 106.8456),
    "Surabaya, Indonesia": (-7.2575, 112.7521),
    "Bandung, Indonesia": (-6.9175, 107.6191),
    "Medan, Indonesia": (3.5952, 98.6722),
    "Denpasar (Bali), Indonesia": (-8.6705, 115.2126),
    "Yogyakarta, Indonesia": (-7.7956, 110.3695),
    "Kuala Lumpur, Malaysia": (3.1390, 101.6869),
    "George Town, Malaysia": (5.4141, 100.3288),
    "Johor Bahru, Malaysia": (1.4927, 103.7414),
    "Singapore": (1.3521, 103.8198),
    "Manila, Philippines": (14.5995, 120.9842),
    "Cebu, Philippines": (10.3157, 123.8854),
    "Davao, Philippines": (7.1907, 125.4553),
    "Phnom Penh, Cambodia": (11.5625, 104.9160),
    "Vientiane, Laos": (17.9757, 102.6331),
    "Naypyidaw, Myanmar": (19.7633, 96.0785),
    "Dili, Timor-Leste": (-8.5569, 125.5789),
    "Bandar Seri Begawan, Brunei": (4.9031, 114.9398),
    # ── CHINA ─────────────────────────────────────────────────────────────────
    "Beijing, China": (39.9042, 116.4074),
    "Shanghai, China": (31.2304, 121.4737),
    "Guangzhou, China": (23.1291, 113.2644),
    "Shenzhen, China": (22.5431, 114.0579),
    "Chengdu, China": (30.5728, 104.0668),
    "Wuhan, China": (30.5928, 114.3055),
    "Chongqing, China": (29.4316, 106.9123),
    "Xian, China": (34.3416, 108.9398),
    "Nanjing, China": (32.0603, 118.7969),
    "Hangzhou, China": (30.2741, 120.1551),
    "Tianjin, China": (39.3434, 117.3616),
    "Harbin, China": (45.8038, 126.5349),
    "Urumqi, China": (43.8256, 87.6168),
    "Lhasa, Tibet, China": (29.6500, 91.1000),
    "Kunming, China": (24.8801, 102.8329),
    "Hong Kong, China": (22.3193, 114.1694),
    "Macau, China": (22.1987, 113.5439),
    # ── JAPAN & KOREA ─────────────────────────────────────────────────────────
    "Tokyo, Japan": (35.6762, 139.6503),
    "Osaka, Japan": (34.6937, 135.5023),
    "Kyoto, Japan": (35.0116, 135.7681),
    "Yokohama, Japan": (35.4437, 139.6380),
    "Sapporo, Japan": (43.0618, 141.3545),
    "Nagoya, Japan": (35.1815, 136.9066),
    "Fukuoka, Japan": (33.5904, 130.4017),
    "Hiroshima, Japan": (34.3853, 132.4553),
    "Seoul, South Korea": (37.5665, 126.9780),
    "Busan, South Korea": (35.1796, 129.0756),
    "Incheon, South Korea": (37.4563, 126.7052),
    "Daegu, South Korea": (35.8714, 128.6014),
    "Pyongyang, North Korea": (39.0392, 125.7625),
    "Taipei, Taiwan": (25.0330, 121.5654),
    # ── CENTRAL ASIA ──────────────────────────────────────────────────────────
    "Tashkent, Uzbekistan": (41.2995, 69.2401),
    "Samarkand, Uzbekistan": (39.6270, 66.9750),
    "Bukhara, Uzbekistan": (39.7680, 64.4556),
    "Almaty, Kazakhstan": (43.2220, 76.8512),
    "Nur-Sultan, Kazakhstan": (51.1801, 71.4460),
    "Bishkek, Kyrgyzstan": (42.8746, 74.5698),
    "Dushanbe, Tajikistan": (38.5598, 68.7870),
    "Ashgabat, Turkmenistan": (37.9601, 58.3261),
    # ── MIDDLE EAST ───────────────────────────────────────────────────────────
    "Dubai, UAE": (25.2048, 55.2708),
    "Abu Dhabi, UAE": (24.4539, 54.3773),
    "Muscat, Oman": (23.5880, 58.3829),
    "Doha, Qatar": (25.2854, 51.5310),
    "Manama, Bahrain": (26.2235, 50.5876),
    "Kuwait City, Kuwait": (29.3759, 47.9774),
    "Riyadh, Saudi Arabia": (24.6877, 46.7219),
    "Jeddah, Saudi Arabia": (21.4858, 39.1925),
    "Mecca, Saudi Arabia": (21.3891, 39.8579),
    "Medina, Saudi Arabia": (24.5247, 39.5692),
    "Dammam, Saudi Arabia": (26.3927, 49.9777),
    "Sanaa, Yemen": (15.3694, 44.1910),
    "Aden, Yemen": (12.7794, 45.0367),
    "Amman, Jordan": (31.9539, 35.9106),
    "Beirut, Lebanon": (33.8938, 35.5018),
    "Damascus, Syria": (33.5102, 36.2913),
    "Aleppo, Syria": (36.2021, 37.1343),
    "Baghdad, Iraq": (33.3152, 44.3661),
    "Basra, Iraq": (30.5085, 47.7804),
    "Mosul, Iraq": (36.3349, 43.1189),
    "Tehran, Iran": (35.6892, 51.3890),
    "Mashhad, Iran": (36.2605, 59.6168),
    "Isfahan, Iran": (32.6546, 51.6680),
    "Tabriz, Iran": (38.0800, 46.2919),
    "Shiraz, Iran": (29.5918, 52.5837),
    "Ankara, Turkey": (39.9334, 32.8597),
    "Istanbul, Turkey": (41.0082, 28.9784),
    "Izmir, Turkey": (38.4237, 27.1428),
    "Antalya, Turkey": (36.8969, 30.7133),
    "Jerusalem, Israel/Palestine": (31.7683, 35.2137),
    "Tel Aviv, Israel": (32.0853, 34.7818),
    "Gaza, Palestine": (31.5017, 34.4674),
    # ── RUSSIA ────────────────────────────────────────────────────────────────
    "Moscow, Russia": (55.7558, 37.6173),
    "Saint Petersburg, Russia": (59.9343, 30.3351),
    "Novosibirsk, Russia": (54.9885, 82.9207),
    "Yekaterinburg, Russia": (56.8389, 60.6057),
    "Vladivostok, Russia": (43.1198, 131.8869),
    "Kazan, Russia": (55.8304, 49.0661),
    "Krasnoyarsk, Russia": (56.0153, 92.8932),
    # ── EUROPE ────────────────────────────────────────────────────────────────
    "London, England, UK": (51.5074, -0.1278),
    "Birmingham, England, UK": (52.4862, -1.8904),
    "Manchester, England, UK": (53.4808, -2.2426),
    "Glasgow, Scotland, UK": (55.8642, -4.2518),
    "Edinburgh, Scotland, UK": (55.9533, -3.1883),
    "Dublin, Ireland": (53.3498, -6.2603),
    "Paris, France": (48.8566, 2.3522),
    "Lyon, France": (45.7640, 4.8357),
    "Marseille, France": (43.2965, 5.3698),
    "Berlin, Germany": (52.5200, 13.4050),
    "Hamburg, Germany": (53.5511, 9.9937),
    "Munich, Germany": (48.1351, 11.5820),
    "Frankfurt, Germany": (50.1109, 8.6821),
    "Rome, Italy": (41.9028, 12.4964),
    "Milan, Italy": (45.4654, 9.1859),
    "Naples, Italy": (40.8518, 14.2681),
    "Madrid, Spain": (40.4168, -3.7038),
    "Barcelona, Spain": (41.3851, 2.1734),
    "Lisbon, Portugal": (38.7169, -9.1399),
    "Amsterdam, Netherlands": (52.3676, 4.9041),
    "Brussels, Belgium": (50.8503, 4.3517),
    "Zurich, Switzerland": (47.3769, 8.5417),
    "Vienna, Austria": (48.2082, 16.3738),
    "Prague, Czech Republic": (50.0755, 14.4378),
    "Warsaw, Poland": (52.2297, 21.0122),
    "Budapest, Hungary": (47.4979, 19.0402),
    "Bucharest, Romania": (44.4268, 26.1025),
    "Sofia, Bulgaria": (42.6977, 23.3219),
    "Athens, Greece": (37.9838, 23.7275),
    "Belgrade, Serbia": (44.8176, 20.4569),
    "Kyiv, Ukraine": (50.4501, 30.5234),
    "Minsk, Belarus": (53.9045, 27.5615),
    "Riga, Latvia": (56.9496, 24.1052),
    "Tallinn, Estonia": (59.4370, 24.7536),
    "Vilnius, Lithuania": (54.6872, 25.2797),
    "Helsinki, Finland": (60.1699, 24.9384),
    "Stockholm, Sweden": (59.3293, 18.0686),
    "Oslo, Norway": (59.9139, 10.7522),
    "Copenhagen, Denmark": (55.6761, 12.5683),
    "Reykjavik, Iceland": (64.1265, -21.8174),
    "Tbilisi, Georgia": (41.6938, 44.8015),
    "Yerevan, Armenia": (40.1872, 44.5152),
    "Baku, Azerbaijan": (40.4093, 49.8671),
    # ── AFRICA ────────────────────────────────────────────────────────────────
    "Cairo, Egypt": (30.0444, 31.2357),
    "Alexandria, Egypt": (31.2001, 29.9187),
    "Tripoli, Libya": (32.8752, 13.1875),
    "Tunis, Tunisia": (36.8065, 10.1815),
    "Algiers, Algeria": (36.7372, 3.0865),
    "Casablanca, Morocco": (33.5731, -7.5898),
    "Marrakech, Morocco": (31.6295, -7.9811),
    "Khartoum, Sudan": (15.5007, 32.5599),
    "Addis Ababa, Ethiopia": (9.0320, 38.7469),
    "Nairobi, Kenya": (-1.2921, 36.8219),
    "Mombasa, Kenya": (-4.0435, 39.6682),
    "Dar es Salaam, Tanzania": (-6.7924, 39.2083),
    "Kampala, Uganda": (0.3476, 32.5825),
    "Kigali, Rwanda": (-1.9441, 30.0619),
    "Johannesburg, South Africa": (-26.2041, 28.0473),
    "Cape Town, South Africa": (-33.9249, 18.4241),
    "Durban, South Africa": (-29.8587, 31.0218),
    "Pretoria, South Africa": (-25.7479, 28.2293),
    "Lagos, Nigeria": (6.5244, 3.3792),
    "Abuja, Nigeria": (9.0765, 7.3986),
    "Kano, Nigeria": (12.0022, 8.5919),
    "Accra, Ghana": (5.6037, -0.1870),
    "Dakar, Senegal": (14.7167, -17.4677),
    "Abidjan, Ivory Coast": (5.3544, -4.0017),
    "Kinshasa, DRC": (-4.3217, 15.3222),
    "Luanda, Angola": (-8.8368, 13.2343),
    "Nairobi, Kenya": (-1.2921, 36.8219),
    "Mogadishu, Somalia": (2.0469, 45.3182),
    "Djibouti City, Djibouti": (11.5720, 43.1456),
    "Asmara, Eritrea": (15.3229, 38.9251),
    "Antananarivo, Madagascar": (-18.8792, 47.5079),
    "Windhoek, Namibia": (-22.5597, 17.0832),
    "Gaborone, Botswana": (-24.6282, 25.9231),
    "Lusaka, Zambia": (-15.4166, 28.2833),
    "Harare, Zimbabwe": (-17.8252, 31.0335),
    "Maputo, Mozambique": (-25.9692, 32.5732),
    "Bamako, Mali": (12.6392, -8.0029),
    "Ouagadougou, Burkina Faso": (12.3569, -1.5350),
    "Niamey, Niger": (13.5137, 2.1098),
    "N'Djamena, Chad": (12.1048, 15.0444),
    "Yaounde, Cameroon": (3.8480, 11.5021),
    "Lome, Togo": (6.1375, 1.2123),
    "Cotonou, Benin": (6.3703, 2.3912),
    # ── AMERICAS ──────────────────────────────────────────────────────────────
    "New York, New York, USA": (40.7128, -74.0060),
    "Los Angeles, California, USA": (34.0522, -118.2437),
    "Chicago, Illinois, USA": (41.8781, -87.6298),
    "Houston, Texas, USA": (29.7604, -95.3698),
    "Phoenix, Arizona, USA": (33.4484, -112.0740),
    "Philadelphia, Pennsylvania, USA": (39.9526, -75.1652),
    "San Francisco, California, USA": (37.7749, -122.4194),
    "Seattle, Washington, USA": (47.6062, -122.3321),
    "Denver, Colorado, USA": (39.7392, -104.9903),
    "Austin, Texas, USA": (30.2672, -97.7431),
    "Las Vegas, Nevada, USA": (36.1699, -115.1398),
    "Miami, Florida, USA": (25.7617, -80.1918),
    "Atlanta, Georgia, USA": (33.7490, -84.3880),
    "Washington DC, USA": (38.9072, -77.0369),
    "Boston, Massachusetts, USA": (42.3601, -71.0589),
    "Honolulu, Hawaii, USA": (21.3069, -157.8583),
    "Anchorage, Alaska, USA": (61.2181, -149.9003),
    "Toronto, Canada": (43.6532, -79.3832),
    "Montreal, Canada": (45.5017, -73.5673),
    "Vancouver, Canada": (49.2827, -123.1207),
    "Calgary, Canada": (51.0447, -114.0719),
    "Ottawa, Canada": (45.4215, -75.6919),
    "Mexico City, Mexico": (19.4326, -99.1332),
    "Guadalajara, Mexico": (20.6597, -103.3496),
    "Monterrey, Mexico": (25.6866, -100.3161),
    "Cancun, Mexico": (21.1619, -86.8515),
    "Havana, Cuba": (23.1136, -82.3666),
    "Guatemala City, Guatemala": (14.6349, -90.5069),
    "San Jose, Costa Rica": (9.9281, -84.0907),
    "Panama City, Panama": (8.9943, -79.5188),
    "Bogotá, Colombia": (4.7110, -74.0721),
    "Medellín, Colombia": (6.2442, -75.5812),
    "Caracas, Venezuela": (10.4806, -66.9036),
    "Quito, Ecuador": (-0.1807, -78.4678),
    "Lima, Peru": (-12.0464, -77.0428),
    "Cusco, Peru": (-13.5319, -71.9675),
    "La Paz, Bolivia": (-16.5000, -68.1500),
    "Santiago, Chile": (-33.4489, -70.6693),
    "Buenos Aires, Argentina": (-34.6037, -58.3816),
    "Córdoba, Argentina": (-31.4201, -64.1888),
    "Montevideo, Uruguay": (-34.9011, -56.1645),
    "Asuncion, Paraguay": (-25.2867, -57.6470),
    "São Paulo, Brazil": (-23.5505, -46.6333),
    "Rio de Janeiro, Brazil": (-22.9068, -43.1729),
    "Brasília, Brazil": (-15.7801, -47.9292),
    "Salvador, Brazil": (-12.9714, -38.5014),
    "Fortaleza, Brazil": (-3.7319, -38.5267),
    "Belo Horizonte, Brazil": (-19.9191, -43.9386),
    "Manaus, Brazil": (-3.1190, -60.0217),
    "Recife, Brazil": (-8.0539, -34.8811),
    "Porto Alegre, Brazil": (-30.0346, -51.2177),
    # ── AUSTRALIA & OCEANIA ───────────────────────────────────────────────────
    "Sydney, Australia": (-33.8688, 151.2093),
    "Melbourne, Australia": (-37.8136, 144.9631),
    "Brisbane, Australia": (-27.4698, 153.0251),
    "Perth, Australia": (-31.9505, 115.8605),
    "Adelaide, Australia": (-34.9285, 138.6007),
    "Canberra, Australia": (-35.2809, 149.1300),
    "Darwin, Australia": (-12.4634, 130.8456),
    "Auckland, New Zealand": (-36.8509, 174.7645),
    "Wellington, New Zealand": (-41.2866, 174.7756),
    "Suva, Fiji": (-18.1416, 178.4419),
    "Port Moresby, Papua New Guinea": (-9.4438, 147.1803),
    "Papeete, French Polynesia": (-17.5334, -149.5667),
}

# Country bounding boxes for smart fallback: (lat_min, lat_max, lon_min, lon_max)
COUNTRY_BOUNDS = {
    "Afghanistan": (29.4, 38.5, 60.5, 74.9),
    "Albania": (39.6, 42.7, 19.3, 21.1),
    "Algeria": (19.0, 37.2, -8.7, 12.0),
    "Angola": (-18.1, -4.4, 11.7, 24.1),
    "Argentina": (-55.1, -21.8, -73.6, -53.6),
    "Armenia": (38.8, 41.3, 43.4, 46.6),
    "Australia": (-43.6, -10.7, 113.2, 153.6),
    "Austria": (46.4, 49.0, 9.5, 17.2),
    "Azerbaijan": (38.4, 41.9, 44.8, 50.4),
    "Bahrain": (26.0, 26.4, 50.4, 50.7),
    "Bangladesh": (20.7, 26.6, 88.0, 92.7),
    "Belarus": (51.3, 56.2, 23.2, 32.8),
    "Belgium": (49.5, 51.5, 2.5, 6.4),
    "Bolivia": (-22.9, -9.7, -69.7, -57.5),
    "Bosnia": (42.6, 45.3, 15.7, 19.6),
    "Botswana": (-26.9, -18.0, 20.0, 29.4),
    "Brazil": (-33.8, 5.3, -73.1, -28.8),
    "Bulgaria": (41.2, 44.2, 22.4, 28.6),
    "Burkina Faso": (9.4, 15.1, -5.5, 2.4),
    "Burundi": (-4.5, -2.3, 29.0, 30.9),
    "Cambodia": (10.4, 14.7, 102.3, 107.6),
    "Cameroon": (1.7, 13.1, 8.5, 16.2),
    "Canada": (41.7, 83.1, -141.0, -52.6),
    "Chad": (7.5, 23.5, 13.5, 24.0),
    "Chile": (-55.9, -17.5, -75.7, -66.4),
    "China": (18.2, 53.6, 73.5, 134.8),
    "Colombia": (-4.2, 12.5, -79.0, -66.9),
    "Congo": (-5.1, 3.7, 11.2, 18.7),
    "Costa Rica": (8.0, 11.2, -85.9, -82.6),
    "Croatia": (42.4, 46.6, 13.5, 19.5),
    "Cuba": (19.8, 23.3, -84.9, -74.2),
    "Czech Republic": (48.6, 51.1, 12.1, 18.9),
    "DRC": (-13.5, 5.4, 12.2, 31.3),
    "Denmark": (54.6, 57.8, 8.1, 15.2),
    "Djibouti": (10.9, 12.7, 41.8, 43.4),
    "Dominican Republic": (17.5, 19.9, -72.0, -68.4),
    "Ecuador": (-5.1, 1.7, -80.1, -75.2),
    "Egypt": (22.0, 31.7, 25.0, 37.1),
    "El Salvador": (13.1, 14.5, -90.1, -87.7),
    "Eritrea": (12.4, 18.0, 36.4, 43.1),
    "Estonia": (57.5, 59.7, 21.8, 28.2),
    "Ethiopia": (3.4, 15.0, 33.0, 47.9),
    "Finland": (59.8, 70.1, 20.0, 31.6),
    "France": (42.3, 51.1, -4.8, 8.2),
    "Gabon": (-3.9, 2.3, 8.7, 14.5),
    "Georgia": (41.1, 43.6, 40.0, 46.7),
    "Germany": (47.3, 55.1, 6.0, 15.0),
    "Ghana": (4.7, 11.2, -3.3, 1.2),
    "Greece": (35.0, 41.8, 20.0, 26.7),
    "Guatemala": (13.7, 17.8, -92.3, -88.2),
    "Haiti": (18.0, 20.1, -74.5, -71.6),
    "Honduras": (13.0, 16.5, -89.4, -83.2),
    "Hungary": (45.7, 48.6, 16.1, 22.9),
    "Iceland": (63.4, 66.6, -24.5, -13.5),
    "India": (8.1, 37.1, 68.1, 97.4),
    "Indonesia": (-11.1, 6.1, 95.0, 141.0),
    "Iran": (25.1, 39.8, 44.0, 63.4),
    "Iraq": (29.1, 37.4, 38.8, 48.6),
    "Ireland": (51.4, 55.4, -10.5, -6.0),
    "Israel": (29.5, 33.3, 34.3, 35.9),
    "Italy": (37.0, 47.1, 6.6, 18.5),
    "Jamaica": (17.7, 18.5, -78.4, -76.2),
    "Japan": (24.0, 45.5, 122.9, 153.9),
    "Jordan": (29.2, 33.4, 35.0, 39.3),
    "Kazakhstan": (40.6, 55.4, 50.3, 87.3),
    "Kenya": (-4.7, 5.0, 33.9, 41.9),
    "Kuwait": (28.5, 30.1, 46.6, 48.4),
    "Kyrgyzstan": (39.2, 43.2, 69.3, 80.3),
    "Laos": (13.9, 22.5, 100.1, 107.6),
    "Latvia": (55.7, 57.8, 20.9, 27.9),
    "Lebanon": (33.0, 34.7, 35.1, 36.6),
    "Libya": (19.5, 33.2, 9.3, 25.2),
    "Lithuania": (53.9, 56.4, 20.9, 26.8),
    "Madagascar": (-25.7, -11.9, 43.2, 50.5),
    "Malawi": (-17.1, -9.4, 32.7, 35.9),
    "Malaysia": (0.9, 7.4, 99.6, 119.3),
    "Mali": (10.1, 25.0, -4.2, 4.3),
    "Mexico": (14.5, 32.7, -117.1, -86.7),
    "Mongolia": (41.6, 52.2, 87.8, 119.9),
    "Morocco": (27.7, 35.9, -13.2, -0.9),
    "Mozambique": (-26.9, -10.5, 30.2, 40.8),
    "Myanmar": (9.6, 28.5, 92.2, 101.2),
    "Namibia": (-29.0, -16.9, 11.7, 25.3),
    "Nepal": (26.4, 30.4, 80.1, 88.2),
    "Netherlands": (50.8, 53.5, 3.4, 7.2),
    "New Zealand": (-47.2, -34.4, 166.4, 178.6),
    "Nicaragua": (10.7, 15.0, -87.7, -83.2),
    "Niger": (11.7, 23.5, 0.2, 15.9),
    "Nigeria": (4.3, 13.9, 2.7, 14.7),
    "North Korea": (37.7, 42.8, 124.2, 130.7),
    "Norway": (57.9, 71.2, 4.6, 31.1),
    "Oman": (16.6, 26.4, 52.0, 59.8),
    "Pakistan": (23.6, 37.1, 60.9, 77.3),
    "Palestine": (31.2, 32.6, 34.2, 35.6),
    "Panama": (7.2, 9.6, -83.1, -77.2),
    "Papua New Guinea": (-11.7, -1.3, 140.8, 155.6),
    "Paraguay": (-27.6, -19.3, -62.6, -54.3),
    "Peru": (-18.4, -0.0, -81.3, -68.7),
    "Philippines": (4.6, 21.1, 116.9, 126.6),
    "Poland": (49.0, 54.8, 14.1, 24.2),
    "Portugal": (36.9, 42.2, -9.5, -6.2),
    "Qatar": (24.5, 26.2, 50.7, 51.6),
    "Romania": (43.6, 48.3, 20.3, 30.0),
    "Rwanda": (-2.9, -1.1, 28.9, 30.9),
    "Saudi Arabia": (16.4, 32.2, 34.5, 55.7),
    "Senegal": (12.3, 16.7, -17.5, -11.4),
    "Serbia": (42.2, 46.2, 18.8, 23.0),
    "Somalia": (-1.7, 12.0, 40.9, 51.4),
    "South Africa": (-34.8, -22.1, 16.5, 33.0),
    "South Korea": (33.9, 38.6, 126.1, 129.6),
    "Spain": (36.0, 43.8, -9.3, 3.3),
    "Sri Lanka": (5.9, 9.8, 80.0, 81.9),
    "Sudan": (9.3, 23.0, 21.8, 38.6),
    "Sweden": (55.4, 69.1, 11.1, 24.2),
    "Switzerland": (45.8, 47.8, 5.9, 10.5),
    "Syria": (32.3, 37.3, 35.7, 42.4),
    "Taiwan": (21.9, 25.4, 120.1, 122.0),
    "Tajikistan": (36.7, 41.0, 67.4, 75.2),
    "Tanzania": (-11.8, -1.0, 29.3, 40.4),
    "Thailand": (5.6, 20.5, 97.3, 105.6),
    "Togo": (6.1, 11.1, 0.0, 1.8),
    "Tunisia": (30.2, 37.5, 7.5, 11.6),
    "Turkey": (36.0, 42.1, 26.0, 44.8),
    "Turkmenistan": (35.1, 42.8, 52.4, 66.7),
    "Uganda": (-1.5, 4.2, 29.6, 35.0),
    "Ukraine": (44.4, 52.4, 22.1, 40.2),
    "UAE": (22.6, 26.1, 51.6, 56.4),
    "United Kingdom": (49.9, 60.9, -8.2, 1.8),
    "USA": (24.5, 49.4, -125.0, -66.9),
    "Uruguay": (-35.0, -30.1, -58.5, -53.1),
    "Uzbekistan": (37.2, 45.6, 56.0, 73.1),
    "Venezuela": (0.6, 12.2, -73.3, -59.8),
    "Vietnam": (8.6, 23.4, 102.1, 109.5),
    "Yemen": (12.1, 19.0, 42.5, 54.0),
    "Zambia": (-18.1, -8.2, 22.0, 33.7),
    "Zimbabwe": (-22.4, -15.6, 25.2, 33.1),
}

def get_country_from_coords(lat, lon):
    """Find the most specific country a coordinate falls in using bounding boxes."""
    matches = []
    for country, (lat_min, lat_max, lon_min, lon_max) in COUNTRY_BOUNDS.items():
        if lat_min <= lat <= lat_max and lon_min <= lon <= lon_max:
            area = (lat_max - lat_min) * abs(lon_max - lon_min)
            matches.append((area, country))
    if matches:
        matches.sort()
        return matches[0][1]
    return None

def get_location_name_offline(lat, lon):
    """Offline location lookup with tight 0.15° (~16km) city match.
    Falls back to country bounding box, then bare coordinates."""
    best_name = None
    best_dist = float('inf')
    for name, (loc_lat, loc_lon) in POPULAR_LOCATIONS.items():
        dist = ((lat - loc_lat) ** 2 + (lon - loc_lon) ** 2) ** 0.5
        if dist < best_dist:
            best_dist = dist
            best_name = name
    # Tight radius: only claim a city if within ~16 km
    if best_dist < 0.15:
        return best_name
    # Country-level fallback
    country = get_country_from_coords(lat, lon)
    lat_dir = "N" if lat >= 0 else "S"
    lon_dir = "E" if lon >= 0 else "W"
    if country:
        return f"{country} ({abs(lat):.4f}°{lat_dir}, {abs(lon):.4f}°{lon_dir})"
    return f"Location ({abs(lat):.4f}°{lat_dir}, {abs(lon):.4f}°{lon_dir})"

MODULE_INFO = {
    "NDVI": {
        "name": "Normalized Difference Vegetation Index",
        "fields": {
            "Red Band": (0, 100, 50),
            "NIR Band": (0, 100, 70),
            "Temperature (°C)": (0, 50, 25),
            "Humidity (%)": (0, 100, 60),
            "Precipitation (mm)": (0, 200, 50)
        },
        "range": (-1, 1),
        "description": "Measures vegetation health and density"
    },
    "LST": {
        "name": "Land Surface Temperature",
        "fields": {
            "Thermal Band": (0, 100, 50),
            "NDVI Value": (-1, 1, 0.5),
            "Albedo": (0, 1, 0.3),
            "Elevation (m)": (0, 3000, 500),
            "Time of Day": (0, 24, 12)
        },
        "range": (-20, 60),
        "description": "Monitors surface temperature variations"
    },
    "Land Use": {
        "name": "Land Use Classification",
        "fields": {
            "NDVI": (-1, 1, 0.4),
            "Built-up Index": (0, 100, 40),
            "Water Index": (-1, 1, 0.2),
            "Bare Soil Index": (0, 100, 30),
            "Population Density": (0, 10000, 1000)
        },
        "range": (0, 100),
        "description": "Classifies land into different usage categories"
    },
    "Pollution": {
        "name": "Air Pollution Index",
        "fields": {
            "Aerosol Optical Depth": (0, 2, 0.5),
            "NO2 Level": (0, 200, 50),
            "CO Level": (0, 10, 2),
            "PM2.5": (0, 300, 50),
            "Wind Speed": (0, 100, 20)
        },
        "range": (0, 500),
        "description": "Monitors air quality and pollution levels"
    },
    "Soil Moisture": {
        "name": "Soil Moisture Content",
        "fields": {
            "Radar Backscatter": (-30, 0, -15),
            "Temperature": (0, 50, 25),
            "NDVI": (-1, 1, 0.5),
            "Precipitation": (0, 200, 50),
            "Soil Type": (1, 5, 3)
        },
        "range": (0, 100),
        "description": "Estimates soil water content percentage"
    },
    "Water Index": {
        "name": "Water Body Detection Index",
        "fields": {
            "Green Band": (0, 100, 50),
            "NIR Band": (0, 100, 30),
            "SWIR Band": (0, 100, 20),
            "Elevation": (0, 1000, 200),
            "Slope": (0, 90, 10)
        },
        "range": (-1, 1),
        "description": "Identifies and monitors water bodies"
    },
    "Burnt Index": {
        "name": "Burnt Area Index",
        "fields": {
            "NIR Band": (0, 100, 40),
            "SWIR Band": (0, 100, 60),
            "Red Band": (0, 100, 50),
            "Temperature": (0, 60, 30),
            "NDVI": (-1, 1, 0.3)
        },
        "range": (-1, 1),
        "description": "Detects and maps burnt areas"
    },
    "Cloud Detection": {
        "name": "Cloud Coverage Detection",
        "fields": {
            "Blue Band": (0, 100, 70),
            "Green Band": (0, 100, 65),
            "Red Band": (0, 100, 60),
            "NIR Band": (0, 100, 30),
            "Cirrus Band": (0, 100, 50)
        },
        "range": (0, 100),
        "description": "Identifies cloud coverage percentage"
    },
    "Rainfall Estimation": {
        "name": "Rainfall Estimation",
        "fields": {
            "Cloud Top Temperature": (-80, 30, -20),
            "Cloud Optical Depth": (0, 100, 50),
            "Humidity": (0, 100, 70),
            "Pressure": (900, 1100, 1013),
            "Wind Speed": (0, 100, 25)
        },
        "range": (0, 200),
        "description": "Estimates precipitation levels"
    },
    "Wind Speed": {
        "name": "Wind Speed Detection",
        "fields": {
            "Surface Roughness": (0, 10, 3),
            "Temperature Gradient": (-20, 20, 5),
            "Pressure Gradient": (0, 50, 10),
            "Radar Backscatter": (-30, 0, -15),
            "Altitude": (0, 5000, 1000)
        },
        "range": (0, 100),
        "description": "Measures wind velocity"
    }
}

SATELLITES = {
    "Landsat 8": "Earth observation satellite for land imaging",
    "Sentinel-2": "European satellite for vegetation and land monitoring",
    "MODIS (Terra)": "Moderate Resolution Imaging Spectroradiometer",
    "NOAA-20": "Polar-orbiting weather satellite",
    "Cartosat-3": "Indian high-resolution Earth observation satellite"
}

def format_value_with_unit(field_name, value):
    if "temperature" in field_name.lower() or "°c" in field_name.lower():
        if value < 0: return f"{value:.1f}°C (Freezing)"
        elif value < 10: return f"{value:.1f}°C (Cold)"
        elif value < 25: return f"{value:.1f}°C (Moderate)"
        elif value < 35: return f"{value:.1f}°C (Warm)"
        else: return f"{value:.1f}°C (Hot)"
    elif "%" in field_name or "humidity" in field_name.lower():
        if value < 30: return f"{value:.1f}% (Low)"
        elif value < 70: return f"{value:.1f}% (Moderate)"
        else: return f"{value:.1f}% (High)"
    elif "band" in field_name.lower():
        if value < 33: return f"{value:.1f} (Low Reflectance)"
        elif value < 66: return f"{value:.1f} (Medium Reflectance)"
        else: return f"{value:.1f} (High Reflectance)"
    elif "ndvi" in field_name.lower():
        if value < 0: return f"{value:.2f} (Water/Snow)"
        elif value < 0.2: return f"{value:.2f} (Barren)"
        elif value < 0.5: return f"{value:.2f} (Sparse Vegetation)"
        else: return f"{value:.2f} (Dense Vegetation)"
    elif "precipitation" in field_name.lower() or "mm" in field_name.lower():
        if value < 10: return f"{value:.1f}mm (Light)"
        elif value < 50: return f"{value:.1f}mm (Moderate)"
        else: return f"{value:.1f}mm (Heavy)"
    elif "wind" in field_name.lower():
        if value < 20: return f"{value:.1f} km/h (Calm)"
        elif value < 40: return f"{value:.1f} km/h (Breezy)"
        elif value < 60: return f"{value:.1f} km/h (Windy)"
        else: return f"{value:.1f} km/h (Strong Wind)"
    elif "elevation" in field_name.lower() or "(m)" in field_name.lower():
        if value < 500: return f"{value:.0f}m (Low Altitude)"
        elif value < 1500: return f"{value:.0f}m (Medium Altitude)"
        else: return f"{value:.0f}m (High Altitude)"
    elif "pm2.5" in field_name.lower():
        if value < 50: return f"{value:.1f} μg/m³ (Good)"
        elif value < 100: return f"{value:.1f} μg/m³ (Moderate)"
        else: return f"{value:.1f} μg/m³ (Unhealthy)"
    else:
        return f"{value:.2f}"

def predict_value(module, data):
    if isinstance(data, pd.DataFrame):
        numeric_df = data.select_dtypes(include=[np.number])
        if len(numeric_df.columns) == 0:
            return 0.0
        if module == "NDVI":
            if 'Red Band' in numeric_df.columns and 'NIR Band' in numeric_df.columns:
                red = numeric_df['Red Band'].mean(); nir = numeric_df['NIR Band'].mean()
                prediction = (nir - red) / (nir + red + 0.0001)
            else:
                prediction = (numeric_df.mean().mean() - 50) / 50
        elif module == "LST": prediction = numeric_df.mean().mean() * 0.6 - 10
        elif module == "Land Use": prediction = numeric_df.mean().mean() * 0.8
        elif module == "Pollution": prediction = numeric_df.mean().mean() * 2.5
        elif module == "Soil Moisture": prediction = abs(numeric_df.mean().mean()) * 1.2
        elif module == "Water Index": prediction = (numeric_df.mean().mean() - 50) / 50
        elif module == "Burnt Index": prediction = (numeric_df.mean().mean() - 50) / 60
        elif module == "Cloud Detection": prediction = numeric_df.mean().mean() * 0.9
        elif module == "Rainfall Estimation": prediction = abs(numeric_df.mean().mean()) * 1.5
        elif module == "Wind Speed": prediction = abs(numeric_df.mean().mean()) * 0.8
        else: prediction = numeric_df.mean().mean()
    else:
        values = np.array(list(data.values()))
        if module == "NDVI":
            if 'Red Band' in data and 'NIR Band' in data:
                red = data['Red Band']; nir = data['NIR Band']
                prediction = (nir - red) / (nir + red + 0.0001)
            else:
                prediction = (np.mean(values) - 50) / 50
        elif module == "LST": prediction = np.mean(values) * 0.6 - 10
        elif module == "Land Use": prediction = np.mean(values) * 0.8
        elif module == "Pollution": prediction = np.mean(values) * 2.5
        elif module == "Soil Moisture": prediction = abs(np.mean(values)) * 1.2
        elif module == "Water Index": prediction = (np.mean(values) - 50) / 50
        elif module == "Burnt Index": prediction = (np.mean(values) - 50) / 60
        elif module == "Cloud Detection": prediction = np.mean(values) * 0.9
        elif module == "Rainfall Estimation": prediction = abs(np.mean(values)) * 1.5
        elif module == "Wind Speed": prediction = abs(np.mean(values)) * 0.8
        else: prediction = np.mean(values)
    min_val, max_val = MODULE_INFO[module]["range"]
    return np.clip(prediction, min_val, max_val)

def get_prediction_message(module, prediction):
    messages = {
        "NDVI": [
            (0.6, 1.0, f"🟢 Excellent: {prediction:.3f} - Dense, healthy vegetation detected."),
            (0.2, 0.6, f"🟡 Moderate: {prediction:.3f} - Moderate vegetation cover."),
            (-1.0, 0.2, f"🔴 Poor: {prediction:.3f} - Sparse or no vegetation.")
        ],
        "LST": [
            (35, 60, f"🔴 Very Hot: {prediction:.2f}°C - Extremely high surface temperature."),
            (15, 35, f"🟡 Warm: {prediction:.2f}°C - Moderate to warm surface temperature."),
            (-20, 15, f"🔵 Cool: {prediction:.2f}°C - Low surface temperature.")
        ],
        "Land Use": [
            (65, 100, f"🏙️ Urban: {prediction:.2f} - Highly developed urban area."),
            (35, 65, f"🏘️ Mixed: {prediction:.2f} - Mixed land use."),
            (0, 35, f"🌾 Rural: {prediction:.2f} - Predominantly agricultural or natural land.")
        ],
        "Pollution": [
            (200, 500, f"🔴 Hazardous: {prediction:.2f} - Severe air pollution."),
            (80, 200, f"🟡 Unhealthy: {prediction:.2f} - Moderate pollution levels."),
            (0, 80, f"🟢 Good: {prediction:.2f} - Air quality is acceptable.")
        ],
        "Soil Moisture": [
            (70, 100, f"💧 Saturated: {prediction:.2f}% - Very high soil moisture."),
            (35, 70, f"🟢 Adequate: {prediction:.2f}% - Good soil moisture levels."),
            (0, 35, f"🟤 Dry: {prediction:.2f}% - Low soil moisture.")
        ],
        "Water Index": [
            (0.3, 1.0, f"💦 Water: {prediction:.3f} - Clear water body detected."),
            (0.0, 0.3, f"🟡 Possible Water: {prediction:.3f} - Possible water or wet area."),
            (-1.0, 0.0, f"🏜️ No Water: {prediction:.3f} - No water detected.")
        ],
        "Burnt Index": [
            (0.4, 1.0, f"🔥 Severely Burnt: {prediction:.3f} - Recent severe fire damage detected."),
            (0.1, 0.4, f"🟡 Moderately Burnt: {prediction:.3f} - Partial burn area."),
            (-1.0, 0.1, f"🟢 Unburnt: {prediction:.3f} - No fire damage.")
        ],
        "Cloud Detection": [
            (70, 100, f"☁️ Overcast: {prediction:.2f}% - Heavy cloud cover."),
            (30, 70, f"⛅ Partly Cloudy: {prediction:.2f}% - Moderate cloud coverage."),
            (0, 30, f"☀️ Clear: {prediction:.2f}% - Minimal clouds. Excellent visibility.")
        ],
        "Rainfall Estimation": [
            (80, 200, f"🌧️ Heavy Rain: {prediction:.2f}mm - Intense rainfall expected."),
            (20, 80, f"🌦️ Moderate Rain: {prediction:.2f}mm - Moderate precipitation levels."),
            (0, 20, f"🌤️ Light/No Rain: {prediction:.2f}mm - Little to no rainfall.")
        ],
        "Wind Speed": [
            (60, 100, f"💨 Storm: {prediction:.2f} km/h - Very strong winds."),
            (25, 60, f"🌬️ Moderate Wind: {prediction:.2f} km/h - Moderate wind speeds."),
            (0, 25, f"🍃 Light Wind: {prediction:.2f} km/h - Calm to light wind conditions.")
        ]
    }
    for min_val, max_val, msg in messages[module]:
        if min_val <= prediction <= max_val:
            return msg
    return messages[module][0][2]

CHART_DEFINITIONS = {
    "radar": "Shows all your input values in a circular pattern, making it easy to see which parameters are higher or lower at a glance.",
    "bar": "Displays each parameter as a vertical bar with human-readable labels, allowing you to quickly compare their values side by side.",
    "gauge": "Shows the main parameter on a speedometer-like dial, indicating where your value falls within the normal range.",
    "waterfall": "Illustrates how each parameter adds up to contribute to the final analysis, showing positive and negative impacts.",
    "sunburst": "Presents your data in nested circles, showing the relationship between the module and all its parameters.",
    "line": "Tracks how values change over time in your dataset, helping you spot trends and patterns.",
    "box": "Shows the spread of your data with the middle line as the average and boxes showing the data range.",
    "scatter_matrix": "Compares every parameter against each other to find relationships and patterns in your data.",
    "histogram": "Shows how frequently different values appear in your dataset, revealing the data distribution.",
    "3d_scatter": "Displays three parameters in 3D space, helping you see complex relationships between measurements.",
    "area": "Shows cumulative values stacked on top of each other, revealing the total contribution over time.",
    "heatmap": "Uses colors to show how strongly different parameters are related to each other (red = strong, blue = weak).",
    "violin": "Combines a box plot with the shape of your data distribution, showing both average and spread.",
    "parallel": "Connects multiple parameters with lines, making it easy to trace individual data points across all measurements.",
    "bubble": "Uses bubble size to represent a third dimension, showing three parameters at once on a 2D chart.",
    "ohlc": "Shows the range of values from highest to lowest for each parameter.",
    "contour": "Creates a topographic-style map showing how values change across your data area.",
    "funnel": "Ranks parameters from largest to smallest, showing the relative magnitude of each measurement.",
    "polar_bar": "Arranges bars in a circle instead of a row, providing a unique view of parameter comparisons.",
    "treemap": "Uses boxes of different sizes to show the relative importance of each parameter at a glance."
}

SPACE_LAYOUT = dict(
    paper_bgcolor='rgba(0, 0, 0, 1)',
    plot_bgcolor='rgba(0, 0, 0, 1)',
    font=dict(color='#E0E0FF', family='Arial, sans-serif'),
    xaxis=dict(gridcolor='rgba(100, 150, 255, 0.2)', zerolinecolor='rgba(100, 150, 255, 0.3)', color='#B0B0FF'),
    yaxis=dict(gridcolor='rgba(100, 150, 255, 0.2)', zerolinecolor='rgba(100, 150, 255, 0.3)', color='#B0B0FF')
)

def create_viz_realtime(module, data):
    viz = []
    names, vals = list(data.keys()), list(data.values())
    readable_labels = [format_value_with_unit(name, val) for name, val in zip(names, vals)]
    fig1 = go.Figure(go.Scatterpolar(
        r=vals, theta=names, fill='toself',
        line=dict(color='#667eea', width=3),
        fillcolor='rgba(102, 126, 234, 0.3)',
        text=readable_labels,
        hovertemplate='<b>%{theta}</b><br>%{text}<extra></extra>'
    ))
    fig1.update_layout(**SPACE_LAYOUT, polar=dict(
        radialaxis=dict(visible=True, gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
        angularaxis=dict(gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
        bgcolor='rgba(0, 0, 0, 1)'
    ), title=f"🌟 {module} - Parameters Overview")
    viz.append((fig1, CHART_DEFINITIONS["radar"]))
    fig2 = go.Figure(go.Bar(
        x=names, y=vals,
        marker=dict(color=vals, colorscale='Plasma', line=dict(color='rgba(100, 150, 255, 0.5)', width=2)),
        text=readable_labels, textposition='auto',
        textfont=dict(color='white', size=12),
        hovertemplate='<b>%{x}</b><br>%{text}<extra></extra>'
    ))
    fig2.update_layout(**SPACE_LAYOUT, title=f"📊 {module} - Individual Values", xaxis_title="Parameters", yaxis_title="Values")
    viz.append((fig2, CHART_DEFINITIONS["bar"]))
    fig3 = go.Figure(go.Indicator(
        mode="gauge+number", value=vals[0],
        title={'text': f"{names[0]}<br>{format_value_with_unit(names[0], vals[0])}", 'font': {'color': '#FFFFFF', 'size': 16}},
        number={'font': {'color': '#FFFFFF', 'size': 32}},
        gauge={
            'axis': {'range': [MODULE_INFO[module]["fields"][names[0]][0], MODULE_INFO[module]["fields"][names[0]][1]], 'tickcolor': '#B0B0FF'},
            'bar': {'color': "#667eea", 'thickness': 0.75},
            'bgcolor': 'rgba(20, 20, 60, 0.3)',
            'bordercolor': 'rgba(100, 150, 255, 0.5)', 'borderwidth': 2,
            'steps': [
                {'range': [MODULE_INFO[module]["fields"][names[0]][0], MODULE_INFO[module]["fields"][names[0]][1]/3], 'color': "rgba(50, 50, 100, 0.5)"},
                {'range': [MODULE_INFO[module]["fields"][names[0]][1]/3, 2*MODULE_INFO[module]["fields"][names[0]][1]/3], 'color': "rgba(70, 70, 120, 0.5)"}
            ],
            'threshold': {'line': {'color': "#FF6B6B", 'width': 4}, 'thickness': 0.75, 'value': vals[0]}
        }
    ))
    fig3.update_layout(**SPACE_LAYOUT, title=f"🎯 {module} - Primary Parameter", height=400)
    viz.append((fig3, CHART_DEFINITIONS["gauge"]))
    fig4 = go.Figure(go.Waterfall(
        x=names, y=vals, text=readable_labels, textposition="outside",
        textfont=dict(color='white'),
        connector={"line": {"color": "rgba(100, 150, 255, 0.5)", "width": 2}},
        decreasing={"marker": {"color": "#FF7675", "line": {"color": "rgba(255, 255, 255, 0.3)", "width": 1}}},
        increasing={"marker": {"color": "#74B9FF", "line": {"color": "rgba(255, 255, 255, 0.3)", "width": 1}}},
        hovertemplate='<b>%{x}</b><br>%{text}<extra></extra>'
    ))
    fig4.update_layout(**SPACE_LAYOUT, title=f"💧 {module} - Contribution Analysis")
    viz.append((fig4, CHART_DEFINITIONS["waterfall"]))
    cats = [module] + names
    pars = [""] + [module]*len(names)
    vs = [sum([abs(v) for v in vals])] + [abs(v) for v in vals]
    fig5 = go.Figure(go.Sunburst(
        labels=cats, parents=pars, values=vs,
        marker=dict(colors=['#667eea', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DFE6E9'],
                    line=dict(color='rgba(100, 150, 255, 0.5)', width=2)),
        hovertemplate='<b>%{label}</b><br>Value: %{value:.2f}<extra></extra>'
    ))
    fig5.update_layout(**SPACE_LAYOUT, title=f"☀️ {module} - Hierarchical View")
    viz.append((fig5, CHART_DEFINITIONS["sunburst"]))
    return viz

def create_viz_dataset(module, df):
    viz = []
    nc = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(nc) == 0:
        st.warning("⚠️ No numeric columns found in the dataset.")
        return viz
    x = df['Date'] if 'Date' in df.columns else list(range(len(df)))
    colors = ['#667eea', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    fig1 = go.Figure()
    for i, c in enumerate(nc[:3]):
        fig1.add_trace(go.Scatter(x=x, y=df[c], mode='lines+markers', name=c,
            line=dict(color=colors[i % len(colors)], width=3),
            marker=dict(size=8, line=dict(color='white', width=1)),
            hovertemplate=f'<b>{c}</b><br>Value: %{{y:.2f}}<extra></extra>'))
    fig1.update_layout(**SPACE_LAYOUT, title=f"📈 {module} - Temporal Analysis", hovermode='x unified',
                       xaxis_title="Time" if 'Date' in df.columns else "Index", yaxis_title="Values",
                       legend=dict(bgcolor='rgba(0, 0, 0, 0.9)', bordercolor='rgba(100, 150, 255, 0.5)', borderwidth=1))
    viz.append((fig1, CHART_DEFINITIONS["line"]))
    fig2 = go.Figure()
    for i, c in enumerate(nc[:5]):
        fig2.add_trace(go.Box(y=df[c], name=c, boxmean='sd',
            marker=dict(color=colors[i % len(colors)]),
            line=dict(color='rgba(100, 150, 255, 0.7)'),
            hovertemplate=f'<b>{c}</b><br>Value: %{{y:.2f}}<extra></extra>'))
    fig2.update_layout(**SPACE_LAYOUT, title=f"📦 {module} - Distribution", yaxis_title="Values")
    viz.append((fig2, CHART_DEFINITIONS["box"]))
    if len(nc) >= 2:
        fig3 = px.scatter_matrix(df[nc[:4]], dimensions=nc[:4], color_discrete_sequence=['#667eea'])
        fig3.update_layout(**SPACE_LAYOUT, title=f"🔍 {module} - Correlations", height=600)
        viz.append((fig3, CHART_DEFINITIONS["scatter_matrix"]))
    fig4 = go.Figure()
    for i, c in enumerate(nc[:3]):
        fig4.add_trace(go.Histogram(x=df[c], name=c, opacity=0.7,
            marker=dict(color=colors[i % len(colors)], line=dict(color='rgba(255, 255, 255, 0.3)', width=1)),
            hovertemplate=f'<b>{c}</b><br>Count: %{{y}}<extra></extra>'))
    fig4.update_layout(**SPACE_LAYOUT, title=f"📊 {module} - Frequency Distribution",
                       barmode='overlay', xaxis_title="Value", yaxis_title="Frequency")
    viz.append((fig4, CHART_DEFINITIONS["histogram"]))
    if len(nc) >= 3:
        fig5 = go.Figure(go.Scatter3d(
            x=df[nc[0]], y=df[nc[1]], z=df[nc[2]], mode='markers',
            marker=dict(size=6, color=df[nc[0]], colorscale='Viridis', showscale=True,
                        colorbar=dict(title=dict(text=nc[0], font=dict(color='#FFFFFF')), tickfont=dict(color='#B0B0FF')),
                        line=dict(color='rgba(255, 255, 255, 0.2)', width=0.5)),
            text=[f"{nc[0]}: {v0:.2f}<br>{nc[1]}: {v1:.2f}<br>{nc[2]}: {v2:.2f}" for v0, v1, v2 in zip(df[nc[0]], df[nc[1]], df[nc[2]])],
            hovertemplate='%{text}<extra></extra>'
        ))
        fig5.update_layout(**SPACE_LAYOUT, title=f"🌌 {module} - 3D Relationship",
                           scene=dict(
                               xaxis=dict(title=nc[0], gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
                               yaxis=dict(title=nc[1], gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
                               zaxis=dict(title=nc[2], gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
                               bgcolor='rgba(0, 0, 0, 1)'
                           ))
        viz.append((fig5, CHART_DEFINITIONS["3d_scatter"]))
    return viz

def create_viz_api(module, df):
    viz = []
    nc = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(nc) == 0:
        st.warning("⚠️ No numeric columns found.")
        return viz
    colors = ['#667eea', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    fig1 = go.Figure()
    for i, c in enumerate(nc[:3]):
        fig1.add_trace(go.Scatter(x=list(range(len(df))), y=df[c], mode='lines', name=c,
            fill='tonexty', stackgroup='one',
            line=dict(color=colors[i % len(colors)], width=2),
            hovertemplate=f'<b>{c}</b><br>Value: %{{y:.2f}}<extra></extra>'))
    fig1.update_layout(**SPACE_LAYOUT, title=f"🌊 {module} - Stacked Area Analysis",
                       xaxis_title="Record Index", yaxis_title="Values")
    viz.append((fig1, CHART_DEFINITIONS["area"]))
    if len(nc) >= 2:
        corr = df[nc].corr()
        fig2 = go.Figure(go.Heatmap(
            z=corr.values, x=corr.columns, y=corr.columns,
            colorscale='RdBu', zmid=0,
            text=corr.values.round(2), texttemplate='%{text}',
            textfont=dict(color='white'),
            hovertemplate='<b>%{x} vs %{y}</b><br>Correlation: %{z:.2f}<extra></extra>',
            colorbar=dict(tickfont=dict(color='#B0B0FF'))
        ))
        fig2.update_layout(**SPACE_LAYOUT, title=f"🔥 {module} - Correlation Matrix")
    else:
        fig2 = go.Figure(go.Bar(x=nc, y=df[nc].mean().values,
            marker=dict(color=df[nc].mean().values, colorscale='Plasma',
                        line=dict(color='rgba(100, 150, 255, 0.5)', width=2)),
            text=[format_value_with_unit(c, v) for c, v in zip(nc, df[nc].mean().values)],
            hovertemplate='<b>%{x}</b><br>%{text}<extra></extra>'))
        fig2.update_layout(**SPACE_LAYOUT, title=f"📊 {module} - Parameter Averages")
    viz.append((fig2, CHART_DEFINITIONS["heatmap"]))
    fig3 = go.Figure()
    for i, c in enumerate(nc[:4]):
        fig3.add_trace(go.Violin(y=df[c], name=c, box_visible=True, meanline_visible=True,
            fillcolor=f'rgba{tuple(list(int(colors[i%len(colors)].lstrip("#")[j:j+2], 16) for j in (0,2,4))+[0.5])}',
            line=dict(color=colors[i % len(colors)]),
            hovertemplate=f'<b>{c}</b><br>Value: %{{y:.2f}}<extra></extra>'))
    fig3.update_layout(**SPACE_LAYOUT, title=f"🎻 {module} - Density Distribution", yaxis_title="Values")
    viz.append((fig3, CHART_DEFINITIONS["violin"]))
    fig4 = go.Figure(go.Parcoords(
        line=dict(color=df[nc[0]], colorscale='Jet', showscale=True,
                  cmin=df[nc[0]].min(), cmax=df[nc[0]].max(),
                  colorbar=dict(tickfont=dict(color='#B0B0FF'))),
        dimensions=[dict(label=c, values=df[c], range=[df[c].min(), df[c].max()]) for c in nc[:5]]
    ))
    fig4.update_layout(**SPACE_LAYOUT, title=f"🌈 {module} - Multi-Dimensional Analysis")
    viz.append((fig4, CHART_DEFINITIONS["parallel"]))
    if len(nc) >= 3:
        fig5 = go.Figure(go.Scatter(
            x=df[nc[0]], y=df[nc[1]], mode='markers',
            marker=dict(size=df[nc[2]]/df[nc[2]].max()*50, color=df[nc[0]], colorscale='Plasma', showscale=True,
                        line=dict(color='rgba(255, 255, 255, 0.3)', width=1),
                        colorbar=dict(title=dict(text=nc[0], font=dict(color='#FFFFFF')), tickfont=dict(color='#B0B0FF'))),
            text=[f"{nc[0]}: {v0:.2f}<br>{nc[1]}: {v1:.2f}<br>{nc[2]}: {v2:.2f}" for v0, v1, v2 in zip(df[nc[0]], df[nc[1]], df[nc[2]])],
            hovertemplate='%{text}<extra></extra>'))
        fig5.update_layout(**SPACE_LAYOUT, title=f"🫧 {module} - Bubble Chart Analysis",
                           xaxis_title=nc[0], yaxis_title=nc[1])
    else:
        fig5 = go.Figure(go.Scatter(x=list(range(len(df))), y=df[nc[0]], mode='markers',
            marker=dict(size=10, color=df[nc[0]], colorscale='Plasma', showscale=True,
                        line=dict(color='rgba(255, 255, 255, 0.3)', width=1),
                        colorbar=dict(tickfont=dict(color='#B0B0FF'))),
            hovertemplate=f'<b>{nc[0]}</b><br>Value: %{{y:.2f}}<extra></extra>'))
        fig5.update_layout(**SPACE_LAYOUT, title=f"🫧 {module} - Bubble Chart")
    viz.append((fig5, CHART_DEFINITIONS["bubble"]))
    return viz

def create_viz_satellite(module, df):
    viz = []
    nc = df.select_dtypes(include=[np.number]).columns.tolist()
    if len(nc) == 0:
        st.warning("⚠️ No numeric columns found.")
        return viz
    colors = ['#667eea', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
    if len(nc) >= 4:
        fig1 = go.Figure(go.Ohlc(
            x=df.index, open=df[nc[0]], high=df[nc[1]], low=df[nc[2]], close=df[nc[3]],
            name="OHLC",
            increasing=dict(line=dict(color='#74B9FF')),
            decreasing=dict(line=dict(color='#FF7675')),
            hovertemplate='<b>Index: %{x}</b><br>Open: %{open:.2f}<br>High: %{high:.2f}<br>Low: %{low:.2f}<br>Close: %{close:.2f}<extra></extra>'
        ))
        fig1.update_layout(**SPACE_LAYOUT, title=f"📉 {module} - Range Analysis",
                           xaxis_title="Record Index", yaxis_title="Values")
        viz.append((fig1, CHART_DEFINITIONS["ohlc"]))
    if len(nc) >= 2:
        fig2 = go.Figure(go.Contour(
            z=[df[nc[0]].values, df[nc[1]].values], colorscale='Earth',
            contours=dict(showlabels=True, labelfont=dict(color='white')),
            hovertemplate='<b>Value: %{z:.2f}</b><extra></extra>',
            colorbar=dict(tickfont=dict(color='#B0B0FF'))
        ))
        fig2.update_layout(**SPACE_LAYOUT, title=f"🗺️ {module} - Spatial Distribution")
        viz.append((fig2, CHART_DEFINITIONS["contour"]))
    avg = df[nc[:5]].mean().sort_values(ascending=False)
    fig3 = go.Figure(go.Funnel(
        y=avg.index, x=avg.values, textinfo="value+percent initial",
        textfont=dict(color='white'),
        marker=dict(color=colors[:len(avg)], line=dict(color='rgba(255, 255, 255, 0.3)', width=2)),
        hovertemplate='<b>%{y}</b><br>Average: %{x:.2f}<extra></extra>'
    ))
    fig3.update_layout(**SPACE_LAYOUT, title=f"🔻 {module} - Magnitude Hierarchy")
    viz.append((fig3, CHART_DEFINITIONS["funnel"]))
    av = df[nc[:6]].mean()
    fig4 = go.Figure(go.Barpolar(
        r=av.values, theta=av.index,
        marker=dict(color=colors[:len(av)], line=dict(color='rgba(255, 255, 255, 0.3)', width=2)),
        hovertemplate='<b>%{theta}</b><br>Average: %{r:.2f}<extra></extra>'
    ))
    fig4.update_layout(**SPACE_LAYOUT, title=f"⭕ {module} - Circular Parameter View",
        polar=dict(
            radialaxis=dict(visible=True, gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
            angularaxis=dict(gridcolor='rgba(100, 150, 255, 0.2)', color='#B0B0FF'),
            bgcolor='rgba(0, 0, 0, 1)'
        ))
    viz.append((fig4, CHART_DEFINITIONS["polar_bar"]))
    fig5 = go.Figure(go.Treemap(
        labels=nc[:5], parents=[""]*len(nc[:5]),
        values=df[nc[:5]].mean().values,
        marker=dict(colors=colors[:5], line=dict(color='rgba(100, 150, 255, 0.5)', width=2)),
        text=[format_value_with_unit(c, v) for c, v in zip(nc[:5], df[nc[:5]].mean().values)],
        textfont=dict(color='white'),
        hovertemplate='<b>%{label}</b><br>%{text}<extra></extra>'
    ))
    fig5.update_layout(**SPACE_LAYOUT, title=f"🌳 {module} - Parameter Hierarchy")
    viz.append((fig5, CHART_DEFINITIONS["treemap"]))
    return viz

def fetch_satellite_data(satellite, lat, lon, date, module):
    try:
        st.info(f"🔄 Processing data from {satellite} (Offline Mode)...")
        data = {}
        for field, (mn, mx, _) in MODULE_INFO[module]["fields"].items():
            if "temperature" in field.lower():
                base = 35 - abs(lat) * 0.5
                data[field] = np.random.normal(base, 5, 10)
            elif "ndvi" in field.lower():
                base = 0.6 - abs(lat) * 0.01
                data[field] = np.random.uniform(base - 0.3, base + 0.2, 10)
            else:
                data[field] = np.random.uniform(mn, mx, 10)
        data['Date'] = [date - timedelta(days=x) for x in range(10)]
        df = pd.DataFrame(data)
        st.success(f"✅ Successfully processed {len(df)} data points from {satellite}!")
        location_name = get_location_name_offline(lat, lon)
        st.info(f"📍 Location: **{location_name}** ({lat:.4f}°, {lon:.4f}°) | Date: {date.strftime('%Y-%m-%d')}")
        return df
    except Exception as e:
        st.error(f"❌ Error: {str(e)}")
        return None

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🎯 Configuration Panel")
    mode = st.selectbox("Select Input Mode", [
        "Realtime Mode", "Dataset Mode", "API Mode", "Satellite Interaction Mode"
    ])
    if mode == "Satellite Interaction Mode":
        satellite = st.selectbox("🛰️ Select Satellite", list(SATELLITES.keys()))
        st.caption(f"ℹ️ {SATELLITES[satellite]}")
    else:
        satellite = None
    module = st.selectbox("Select Analysis Module", list(MODULE_INFO.keys()))
    st.markdown(f"**Module Description:**")
    st.info(MODULE_INFO[module]["description"])

# ── Main content ───────────────────────────────────────────────────────────────
data_input = None
proceed = False

if mode == "Realtime Mode":
    st.markdown("### 📊 Realtime Data Input")
    st.write(f"**Module:** {MODULE_INFO[module]['name']}")
    data_input = {}
    cols = st.columns(2)
    for idx, (field, (mn, mx, default)) in enumerate(MODULE_INFO[module]["fields"].items()):
        with cols[idx % 2]:
            data_input[field] = st.slider(field, float(mn), float(mx), float(default), step=(mx-mn)/100)
    if st.button("🚀 Analyze Data", type="primary"):
        proceed = True

elif mode == "Dataset Mode":
    st.markdown("### 📁 Upload Dataset")
    uploaded_file = st.file_uploader("Upload CSV File", type=['csv'])
    if uploaded_file:
        try:
            data_input = pd.read_csv(uploaded_file)
            st.success(f"✅ File uploaded! {len(data_input)} records found.")
            st.dataframe(data_input.head(), use_container_width=True)
            if st.button("🚀 Analyze Data", type="primary"):
                proceed = True
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

elif mode == "API Mode":
    st.markdown("### 🔌 API Data Input - Manual Entry")
    st.info("📝 Enter 10 or more records manually to analyze")
    if 'api_manual_data' not in st.session_state:
        st.session_state['api_manual_data'] = []
    st.markdown("#### Add New Record")
    with st.form("api_data_entry"):
        record = {}
        cols = st.columns(len(MODULE_INFO[module]["fields"]))
        for idx, (field, (mn, mx, default)) in enumerate(MODULE_INFO[module]["fields"].items()):
            with cols[idx % len(cols)]:
                record[field] = st.number_input(field, float(mn), float(mx), float(default),
                                                 step=(mx-mn)/100, key=f"api_{field}")
        col1, col2 = st.columns(2)
        with col1:
            add_record = st.form_submit_button("➕ Add Record", type="secondary")
        with col2:
            clear_all = st.form_submit_button("🗑️ Clear All", type="secondary")
    if add_record:
        st.session_state['api_manual_data'].append(record)
        st.success(f"✅ Record added! Total records: {len(st.session_state['api_manual_data'])}")
    if clear_all:
        st.session_state['api_manual_data'] = []
        st.info("🗑️ All records cleared!")
    if len(st.session_state['api_manual_data']) > 0:
        st.markdown(f"#### Current Records: {len(st.session_state['api_manual_data'])}")
        df_display = pd.DataFrame(st.session_state['api_manual_data'])
        st.dataframe(df_display, use_container_width=True)
        if len(st.session_state['api_manual_data']) >= 10:
            if st.button("🚀 Analyze Data", type="primary"):
                data_input = pd.DataFrame(st.session_state['api_manual_data'])
                proceed = True
        else:
            st.warning(f"⚠️ Please add {10 - len(st.session_state['api_manual_data'])} more record(s) to analyze")
    else:
        st.info("No records added yet. Use the form above to add records.")

elif mode == "Satellite Interaction Mode":
    st.markdown("### 🛰️ Satellite Data Interaction")
    st.write(f"**Satellite:** {satellite}")
    st.caption("⚡ Enter coordinates to view location")
    col1, col2, col3 = st.columns(3)
    with col1:
        latitude = st.number_input("Latitude", -90.0, 90.0, 8.5580, 0.0001, format="%.4f",
                                   help="Enter latitude between -90 and 90")
    with col2:
        longitude = st.number_input("Longitude", -180.0, 180.0, 77.9600, 0.0001, format="%.4f",
                                    help="Enter longitude between -180 and 180")
    with col3:
        fetch_date = st.date_input("Date", value=datetime.now(), max_value=datetime.now())

    # ── Offline location lookup – no warnings, no internet needed ──
    location_name = get_location_name_offline(latitude, longitude)

    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%); 
                padding: 15px; border-radius: 10px; margin: 10px 0;
                border: 2px solid rgba(100, 150, 255, 0.4);">
        <h3 style="color: #FFFFFF; margin: 0; text-align: center;">📍 {location_name}</h3>
        <p style="color: #B0B0FF; margin: 5px 0 0 0; text-align: center; font-size: 14px;">
            Coordinates: {latitude:.4f}°N, {longitude:.4f}°E
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── Map: zoomed in, no red bounding box, just the pin ──
    fig_map = go.Figure()

    # Popular cities markers (always shown as context)
    city_lons, city_lats, city_names = [], [], []
    for name, (clat, clon) in POPULAR_LOCATIONS.items():
        city_lons.append(clon)
        city_lats.append(clat)
        city_names.append(name.split(",")[0])

    fig_map.add_trace(go.Scattergeo(
        lon=city_lons,
        lat=city_lats,
        mode='markers+text',
        marker=dict(size=6, color='rgba(100, 180, 255, 0.6)', symbol='circle',
                    line=dict(width=1, color='rgba(150, 200, 255, 0.8)')),
        text=city_names,
        textposition="top center",
        textfont=dict(size=9, color='rgba(180, 210, 255, 0.8)'),
        name='Popular Cities',
        hovertemplate='<b>%{text}</b><br>Lat: %{lat:.4f}°<br>Lon: %{lon:.4f}°<extra></extra>',
        showlegend=True
    ))

    # Selected location pin
    fig_map.add_trace(go.Scattergeo(
        lon=[longitude],
        lat=[latitude],
        mode='markers+text',
        marker=dict(size=18, color='#FF4444', symbol='circle',
                    line=dict(width=3, color='white')),
        text=[location_name.split("(")[0].strip()],
        textposition="top center",
        textfont=dict(size=13, color='#FFFFFF', family='Arial Black'),
        name='Selected Location',
        hovertemplate=f'<b>{location_name}</b><br>Latitude: {latitude:.4f}°<br>Longitude: {longitude:.4f}°<extra></extra>',
        showlegend=True
    ))

    fig_map.update_geos(
        projection_type="natural earth",
        showcoastlines=True, coastlinecolor="rgba(100, 150, 255, 0.8)",
        showland=True, landcolor="rgba(20, 20, 40, 0.9)",
        showocean=True, oceancolor="rgba(5, 5, 20, 0.95)",
        showlakes=True, lakecolor="rgba(10, 10, 30, 0.9)",
        showcountries=True, countrycolor="rgba(100, 150, 255, 0.5)", countrywidth=1,
        showframe=True, framecolor="rgba(100, 150, 255, 0.3)", framewidth=2,
        resolution=110, bgcolor='rgba(0, 0, 0, 1)',
        # Centre and zoom on the selected point
        center=dict(lat=latitude, lon=longitude),
        lataxis_range=[latitude - 15, latitude + 15],
        lonaxis_range=[longitude - 20, longitude + 20],
    )
    fig_map.update_layout(
        paper_bgcolor='rgba(0, 0, 0, 1)', plot_bgcolor='rgba(0, 0, 0, 1)',
        font=dict(color='#E0E0FF'),
        title=dict(text=f"🌍 Satellite Coverage Map — {location_name}",
                   font=dict(color='#FFFFFF', size=20), x=0.5, xanchor='center'),
        height=600, margin=dict(l=0, r=0, t=50, b=0),
        legend=dict(bgcolor='rgba(20, 20, 60, 0.9)', bordercolor='rgba(100, 150, 255, 0.5)',
                    borderwidth=2, font=dict(color='#E0E0FF'))
    )
    st.plotly_chart(fig_map, use_container_width=True)

    if st.button("🚀 Generate Satellite Data", type="primary"):
        data_input = fetch_satellite_data(satellite, latitude, longitude, fetch_date, module)
        if data_input is not None:
            st.session_state['satellite_data'] = data_input
            st.dataframe(data_input, use_container_width=True)
            csv = data_input.to_csv(index=False)
            st.download_button("📥 Download Data", csv,
                               f"{satellite}_{module}_{fetch_date}.csv", "text/csv")
            proceed = True

    if 'satellite_data' in st.session_state and not proceed:
        if st.button("📊 Analyze Generated Data", type="secondary"):
            data_input = st.session_state['satellite_data']
            proceed = True

# ── Analysis & Visualizations ──────────────────────────────────────────────────
if proceed and data_input is not None:
    st.markdown("---")
    prediction = predict_value(module, data_input)
    message = get_prediction_message(module, prediction)
    satellite_info = f"{satellite} - " if satellite else ""
    st.markdown(
        f'''<div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%); 
                    padding: 20px; border-radius: 10px; text-align: center; margin: 20px 0;
                    border: 2px solid rgba(100, 150, 255, 0.5); box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);">
            <h2 style="color: #FFFFFF; margin: 0; text-shadow: 0 0 10px rgba(100, 150, 255, 0.8);">
                🎯 PREDICTION ({satellite_info}{module}): {message}
            </h2>
        </div>''',
        unsafe_allow_html=True
    )
    st.markdown("### 📈 Data Visualizations")
    if mode == "Realtime Mode":
        visualizations = create_viz_realtime(module, data_input)
    elif mode == "Dataset Mode":
        visualizations = create_viz_dataset(module, data_input)
    elif mode == "API Mode":
        visualizations = create_viz_api(module, data_input)
    else:
        visualizations = create_viz_satellite(module, data_input)
    chart_names = {
        "Realtime Mode": ["Radar Chart", "Bar Chart", "Gauge Chart", "Waterfall Chart", "Sunburst Chart"],
        "Dataset Mode": ["Line Chart", "Box Plot", "Scatter Matrix", "Histogram", "3D Scatter"],
        "API Mode": ["Area Chart", "Correlation Heatmap", "Violin Plot", "Parallel Coordinates", "Bubble Chart"],
        "Satellite Interaction Mode": ["OHLC Chart", "Contour Plot", "Funnel Chart", "Polar Bar Chart", "Treemap"]
    }
    for idx, (fig, definition) in enumerate(visualizations):
        chart_name = chart_names[mode][idx] if idx < len(chart_names[mode]) else f"Chart {idx+1}"
        st.markdown(f"#### {chart_name}")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown(
            f'''<div style="background: rgba(30, 30, 70, 0.6); padding: 15px; border-radius: 8px; 
                        margin-bottom: 20px; border-left: 4px solid #667eea;">
                <p style="color: #B0B0FF; margin: 0; font-size: 14px;">
                    📖 <strong>Definition:</strong> {definition}
                </p>
            </div>''',
            unsafe_allow_html=True
        )
        st.markdown("---")

st.markdown(
    '''<div style="background: rgba(20, 20, 60, 0.7); padding: 15px; border-radius: 8px; 
                text-align: center; margin-top: 30px; border: 1px solid rgba(100, 150, 255, 0.3);">
        <p style="color: #B0B0FF; margin: 0;">
            🛰️ Satellite Data Analytics Tool | Powered by Streamlit & Python
        </p>
    </div>''',
    unsafe_allow_html=True
)