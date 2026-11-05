"""
Entity Generation Module for Konkan Kernel Traders
Generates Products, Customers, Suppliers, Geography, and Enterprise Date Dimension.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Tuple, Dict, Any, List
from src.config.parameters import (
    GEOGRAPHY_DATA,
    PRODUCT_CATALOG,
    CHANNEL_PROFILES,
    TIER_PROFILES,
    START_DATE,
    END_DATE,
)


def generate_geography() -> pd.DataFrame:
    """Generate standardized geography master."""
    return pd.DataFrame(GEOGRAPHY_DATA)


def generate_products() -> pd.DataFrame:
    """Generate product master catalog with 14 commercial SKUs."""
    df = pd.DataFrame(PRODUCT_CATALOG)
    # Drop non-database helper fields if any
    return df.drop(columns=["volume_mix_pct", "initial_stock_kg"])


def generate_date_dimension(start_date: str = START_DATE, end_date: str = END_DATE) -> pd.DataFrame:
    """Generate enterprise date dimension covering 2023-01-01 to 2025-12-31 (1,096 days)."""
    dates = pd.date_range(start=start_date, end=end_date, freq="D")
    records = []

    for dt in dates:
        date_key = int(dt.strftime("%Y%m%d"))
        cal_date = dt.strftime("%Y-%m-%d")
        year = dt.year
        month = dt.month
        quarter = f"Q{dt.quarter}"
        year_quarter = f"{year}-{quarter}"
        month_name = dt.strftime("%B")
        month_year = dt.strftime("%Y-%m")
        day_of_month = dt.day
        day_of_week = dt.isoweekday()  # 1 = Mon, 7 = Sun
        day_name = dt.strftime("%A")
        is_weekend = day_of_week in [6, 7]

        # Indian Fiscal Year (Apr 1 to Mar 31)
        if month >= 4:
            f_year = f"FY{year}-{str(year + 1)[-2:]}"
            f_quarter = f"FQ{dt.quarter - 1}"
            f_month = month - 3
        else:
            f_year = f"FY{year - 1}-{str(year)[-2:]}"
            f_quarter = "FQ4"
            f_month = month + 9

        # Trading Season
        if month in [3, 4, 5, 6]:
            season = "Harvest & Procurement (Mar-Jun)"
            is_festive = False
        elif month == 7:
            season = "Monsoon Lean (Jul)"
            is_festive = False
        elif month in [8, 9, 10, 11]:
            season = "Festive Peak (Aug-Nov)"
            is_festive = True
        else:
            season = "Winter & Wedding (Dec-Feb)"
            is_festive = False

        records.append({
            "date_key": date_key,
            "calendar_date": cal_date,
            "year": year,
            "quarter_name": quarter,
            "year_quarter": year_quarter,
            "month_number": month,
            "month_name": month_name,
            "month_year": month_year,
            "day_of_month": day_of_month,
            "day_of_week_number": day_of_week,
            "day_name": day_name,
            "is_weekend": is_weekend,
            "fiscal_year": f_year,
            "fiscal_quarter": f_quarter,
            "fiscal_month_number": f_month,
            "trading_season": season,
            "is_festive_peak": is_festive,
        })

    return pd.DataFrame(records)


def generate_suppliers(rng: np.random.Generator) -> pd.DataFrame:
    """Generate 18 cashew kernel processing mills, import houses, and brokers."""
    supplier_specs = [
        {"name": "Sawantwadi Cashew Processors Pvt Ltd", "type": "Primary RCN Processor & Miller", "city": "Sawantwadi", "state": "Maharashtra", "code": "27", "lead": 4, "terms": 15, "rating": 4.75},
        {"name": "Konkan Agro Processing Works", "type": "Primary RCN Processor & Miller", "city": "Vengurla", "state": "Maharashtra", "code": "27", "lead": 5, "terms": 15, "rating": 4.80},
        {"name": "Sindhudurg Cashew Millers Cooperative", "type": "Primary RCN Processor & Miller", "city": "Sawantwadi", "state": "Maharashtra", "code": "27", "lead": 6, "terms": 21, "rating": 4.40},
        {"name": "Ratnagiri Premium Kernels LLP", "type": "Primary RCN Processor & Miller", "city": "Ratnagiri", "state": "Maharashtra", "code": "27", "lead": 4, "terms": 15, "rating": 4.65},
        {"name": "Malvan Coastal Cashew Industries", "type": "Primary RCN Processor & Miller", "city": "Vengurla", "state": "Maharashtra", "code": "27", "lead": 5, "terms": 15, "rating": 4.55},
        {"name": "Western Ghats Cashew Products", "type": "Primary RCN Processor & Miller", "city": "Sawantwadi", "state": "Maharashtra", "code": "27", "lead": 6, "terms": 21, "rating": 4.35},
        {"name": "Mangalore Port Importers & Processors", "type": "Port Importer & Processor", "city": "Mangaluru", "state": "Karnataka", "code": "29", "lead": 7, "terms": 30, "rating": 4.70},
        {"name": "Canara Cashew Import Corporation", "type": "Port Importer & Processor", "city": "Mangaluru", "state": "Karnataka", "code": "29", "lead": 8, "terms": 30, "rating": 4.60},
        {"name": "Dakshina Cashew Mills", "type": "Port Importer & Processor", "city": "Mangaluru", "state": "Karnataka", "code": "29", "lead": 7, "terms": 30, "rating": 4.50},
        {"name": "Udupi Marine & Agro Imports", "type": "Port Importer & Processor", "city": "Udupi", "state": "Karnataka", "code": "29", "lead": 8, "terms": 30, "rating": 4.45},
        {"name": "Goa Cashew Processing Unit", "type": "Regional Processing Mill", "city": "Panaji", "state": "Goa", "code": "30", "lead": 4, "terms": 15, "rating": 4.60},
        {"name": "Ponda Cashew Industries Pvt Ltd", "type": "Regional Processing Mill", "city": "Panaji", "state": "Goa", "code": "30", "lead": 4, "terms": 15, "rating": 4.55},
        {"name": "Mandovi Agro Products", "type": "Regional Processing Mill", "city": "Mapusa", "state": "Goa", "code": "30", "lead": 5, "terms": 21, "rating": 4.30},
        {"name": "Belgaum Cashew Roasting & Mills", "type": "Regional Processing Mill", "city": "Belagavi", "state": "Karnataka", "code": "29", "lead": 3, "terms": 15, "rating": 4.40},
        {"name": "Kolhapur Agro Commodity Processors", "type": "Regional Processing Mill", "city": "Kolhapur", "state": "Maharashtra", "code": "27", "lead": 2, "terms": 15, "rating": 4.65},
        {"name": "Sangli Dry Fruit Merchants Syndicate", "type": "Wholesale Aggregator & Broker", "city": "Sangli", "state": "Maharashtra", "code": "27", "lead": 3, "terms": 10, "rating": 4.25},
        {"name": "Kolhapur Grain & Nut Brokers", "type": "Wholesale Aggregator & Broker", "city": "Kolhapur", "state": "Maharashtra", "code": "27", "lead": 2, "terms": 10, "rating": 4.30},
        {"name": "Bunder Cashew Trading Agency", "type": "Wholesale Aggregator & Broker", "city": "Mangaluru", "state": "Karnataka", "code": "29", "lead": 6, "terms": 15, "rating": 4.15},
    ]

    suppliers = []
    contact_firsts = ["Ramesh", "Suresh", "Mahesh", "Ganesh", "Vijay", "Anand", "Prakash", "Dattatray", "Santosh", "Deepak", "Naveen", "Shekhar"]
    contact_lasts = ["Sawant", "Kamat", "Naik", "Prabhu", "Bhat", "Desai", "Patil", "Shetty", "Pai", "Kulkarni", "Fernandes", "Rao"]

    for idx, s in enumerate(supplier_specs, start=1):
        supp_id = f"SUPP-{idx:03d}"
        first = contact_firsts[idx % len(contact_firsts)]
        last = contact_lasts[(idx * 3) % len(contact_lasts)]
        contact_person = f"{first} {last}"
        phone = f"+91 9422{idx:02d} {1000 + idx * 7}"
        email = f"sales@{s['name'].split()[0].lower()}cashews.com"
        gstin = f"{s['code']}AABCS{1000 + idx}G1Z{idx % 9 + 1}"

        suppliers.append({
            "supplier_id": supp_id,
            "supplier_name": s["name"],
            "supplier_type": s["type"],
            "contact_person": contact_person,
            "phone_number": phone,
            "email": email,
            "city": s["city"],
            "state": s["state"],
            "state_code": s["code"],
            "gstin": gstin,
            "lead_time_days": s["lead"],
            "payment_terms_days": s["terms"],
            "quality_rating": s["rating"],
            "is_active": True,
        })

    return pd.DataFrame(suppliers)


def generate_customers(rng: np.random.Generator, target_count: int = 85) -> pd.DataFrame:
    """
    Generate 85 synthetic customer accounts across 5 channels and 3 tiers.
    Injects realistic optional descriptive field flaws into the raw stage.
    """
    # Channel distribution
    channels = list(CHANNEL_PROFILES.keys())
    channel_probs = [CHANNEL_PROFILES[c]["share_of_customers"] for c in channels]
    channel_probs = [p / sum(channel_probs) for p in channel_probs]  # Normalize

    # Target tier distribution: Tier 1 (~18%), Tier 2 (~42%), Tier 3 (~40%)
    tier_probs = [0.18, 0.42, 0.40]
    tiers = ["Tier 1", "Tier 2", "Tier 3"]

    # Target regional distribution of customers
    # Maharashtra: 55%, Goa: 18%, Karnataka: 27%
    cities_mh = [("Pune", "Maharashtra", "27", "411030"), ("Mumbai", "Maharashtra", "27", "400001"), 
                 ("Kolhapur", "Maharashtra", "27", "416001"), ("Sangli", "Maharashtra", "27", "416416"),
                 ("Nashik", "Maharashtra", "27", "422001"), ("Ratnagiri", "Maharashtra", "27", "415612")]
    cities_goa = [("Panaji", "Goa", "30", "403001"), ("Margao", "Goa", "30", "403601"), ("Mapusa", "Goa", "30", "403507")]
    cities_ka = [("Belagavi", "Karnataka", "29", "590001"), ("Hubballi", "Karnataka", "29", "580020"),
                 ("Mangaluru", "Karnataka", "29", "575001"), ("Bengaluru", "Karnataka", "29", "560002"),
                 ("Udupi", "Karnataka", "29", "576101")]

    business_prefixes = {
        "Sweet & Bakery Chains": ["Chitale", "Kaka Halwai", "Mithaiwala", "Haldiram", "Pendu", "Bhikharam", "Royal", "Shree", "Bikaner", "Sathe", "Ganesh", "Gourmet", "Anand", "Mahalaxmi"],
        "Wholesale & APMC Stockists": ["Vashi", "Kolhapur", "Market Yard", "Sangli", "Belgaum", "Coastal", "APMC", "National", "Swastik", "Navbharat", "Kisan", "Universal", "Vardhman"],
        "Hotels, Restaurants & Caterers (HoReCa)": ["Taj", "Grand", "Hotel Panchratna", "Sayaji", "Sun-n-Sand", "Le Royce", "Residency", "Heritage", "Blue Diamond", "Spice Route", "Ambassador"],
        "Food & Snack Manufacturers": ["Chitale Foods", "Haldiram Snacks", "Parle-Agro", "Bikaji", "Balaji", "Pravin Masalewale", "Gits", "Kalyani", "Nilon's", "Everest"],
        "Modern Retail & Supermarkets": ["Dorabjee's", "Nature's Basket", "D-Mart Supercenter", "Reliance Fresh", "Star Bazaar", "More Hypermarket", "Spencers", "Metro Wholesale"],
    }

    business_suffixes = {
        "Sweet & Bakery Chains": ["Bandhu Sweets", "Confectioners LLP", "Mithai Mart", "Bakers & Cafe", "Sweets & Dry Fruits", "Dairy & Confectionery", "Sweet House"],
        "Wholesale & APMC Stockists": ["Traders", "Commodity Agency", "Dry Fruit Syndicate", "Commercial Corporation", "Trading Company", "Merchants LLP"],
        "Hotels, Restaurants & Caterers (HoReCa)": ["Hospitality Ltd", "Dining & Banquet", "Catering Services", "Luxury Resort & Spa", "Kitchens LLP"],
        "Food & Snack Manufacturers": ["Industries Pvt Ltd", "Food Products", "Snack Foods LLP", "Agro Foods Corp", "Baking Systems"],
        "Modern Retail & Supermarkets": ["Retail Supermarket", "Hypermarket", "Fine Foods Mart", "Gourmet Stores"],
    }

    first_names = ["Sunil", "Rajesh", "Pravin", "Nitin", "Sanjay", "Amit", "Milind", "Anand", "Sachin", "Vikram", "Prashant", "Kiran", "Ashok", "Suhas", "Vinod"]
    last_names = ["Chitale", "Joshi", "Kadam", "Patil", "Deshmukh", "Kulkarni", "Shah", "Mehta", "Agarwal", "Bhandari", "Shetty", "Pai", "Kamath", "Hegde"]

    customers = []

    for i in range(1, target_count + 1):
        cust_id = f"CUST-{1000 + i}"
        channel = rng.choice(channels, p=channel_probs)
        tier = rng.choice(tiers, p=tier_probs)

        # Region selection
        state_r = rng.uniform(0, 1)
        if state_r < 0.55:
            city_info = cities_mh[rng.integers(0, len(cities_mh))]
        elif state_r < 0.73:
            city_info = cities_goa[rng.integers(0, len(cities_goa))]
        else:
            city_info = cities_ka[rng.integers(0, len(cities_ka))]

        city, state, state_code, pincode = city_info

        # Business name
        p_list = business_prefixes[channel]
        s_list = business_suffixes[channel]
        p_name = p_list[rng.integers(0, len(p_list))]
        s_name = s_list[rng.integers(0, len(s_list))]
        customer_name = f"{p_name} {s_name} #{i}"
        trade_name = f"{p_name} {s_name.split()[0]}"

        # Contact person
        cf = first_names[rng.integers(0, len(first_names))]
        cl = last_names[rng.integers(0, len(last_names))]
        contact_person = f"{cf} {cl}"

        # Credit terms & limits
        t_info = TIER_PROFILES[tier]
        credit_limit = round(rng.uniform(t_info["credit_limit_min"], t_info["credit_limit_max"]) / 50000) * 50000
        credit_terms = t_info["credit_terms_days"]

        # Phone & Email
        phone = f"+91 {rng.choice([98220, 98230, 94220, 98450, 98810])} {rng.integers(10000, 99999)}"
        email = f"orders@{p_name.lower().replace(' ', '').replace('-', '').replace('\'', '')}{i}.com"
        gstin = f"{state_code}AAAFC{1000 + i}F1Z{i % 9 + 1}"

        # INJECT INTENTIONAL DATA QUALITY FLAWS (for descriptive fields only in raw stage)
        # 1. Mixed casing / spacing in city (~12% rate)
        raw_city = city
        city_flaw = rng.uniform(0, 1)
        if city_flaw < 0.04:
            raw_city = city.lower()
        elif city_flaw < 0.08:
            raw_city = city.upper() + " "
        elif city_flaw < 0.12:
            raw_city = " " + city

        # 2. Trailing whitespace on contact person (~8% rate)
        raw_contact = contact_person
        if rng.uniform(0, 1) < 0.08:
            raw_contact = contact_person + " "

        # 3. Missing phone number (~4% rate)
        raw_phone = phone
        if rng.uniform(0, 1) < 0.04:
            raw_phone = None

        # 4. Missing email (~4% rate, left as null/None, not falsely imputed)
        raw_email = email
        if rng.uniform(0, 1) < 0.04:
            raw_email = None

        # 5. Pincode spacing format flaw (~5% rate)
        raw_pincode = pincode
        if rng.uniform(0, 1) < 0.05:
            raw_pincode = f"{pincode[:3]} {pincode[3:]}"

        # 6. Lowercase GSTIN flaw (~6% rate)
        raw_gstin = gstin
        if rng.uniform(0, 1) < 0.06:
            raw_gstin = gstin.lower()

        customers.append({
            "customer_id": cust_id,
            "customer_name": customer_name,
            "trade_name": trade_name,
            "customer_channel": channel,
            "customer_tier": tier,
            "contact_person": raw_contact,
            "phone_number": raw_phone,
            "email": raw_email,
            "city": raw_city,
            "state": state,
            "state_code": state_code,
            "pincode": raw_pincode,
            "gstin": raw_gstin,
            "credit_limit_inr": credit_limit,
            "credit_terms_days": credit_terms,
            "is_active": True,
        })

    return pd.DataFrame(customers)

