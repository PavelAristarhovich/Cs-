import requests
from bs4 import BeautifulSoup
import json
import time
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

def get_steam_price(item_name):
    try:
        url = f"https://steamcommunity.com/market/listings/730/{item_name}"
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            return None
        match = re.search(r"market_listing_price_with_fee.*?(\d+,\d+)", response.text)
        if match:
            price_str = match.group(1).replace(',', '.')
            return float(price_str)
        return None
    except:
        return None

def get_csgomarket_price(item_name):
    try:
        safe_name = item_name.replace('|', '%7C').replace(' ', '%20')
        url = f"https://market.csgo.com/?search={safe_name}"
        response = requests.get(url, headers=HEADERS)
        if response.status_code != 200:
            return None
        soup = BeautifulSoup(response.text, 'html.parser')
        item = soup.find('a', href=lambda x: x and f"/item/" in x)
        if item:
            price_tag = item.find('div', class_='price')
            if price_tag:
                price_text = price_tag.text.strip().replace('₽', '').replace(' ', '')
                try:
                    return float(price_text)
                except:
                    return None
        return None
    except:
        return None

def analyze_item(item_name):
    base_name = item_name
    is_stattrak = "StatTrak" in item_name or "StatTrak" in item_name
    is_souvenir = "Souvenir" in item_name
    float_match = re.search(r"\((.*?)\)", item_name)
    float_condition = float_match.group(1) if float_match else None

    search_name = re.sub(r"\(.*?\)|StatTrak™?|Souvenir", "", item_name).strip()

    steam_price = get_steam_price(search_name)
    market_price = get_csgomarket_price(search_name)

    if not steam_price or not market_price:
        return None

    STEAM_FEE = 0.15
    MARKET_FEE = 0.08
    WITHDRAW_FEE = 0.03

    cost_with_fee = steam_price / (1 - STEAM_FEE)
    net_income = market_price * (1 - MARKET_FEE) * (1 - WITHDRAW_FEE)
    profit = net_income - cost_with_fee
    roi = (profit / cost_with_fee * 100) if cost_with_fee > 0 else 0

    return {
        "name": item_name,
        "base_name": search_name,
        "steam_price": round(steam_price, 2),
        "market_price": round(market_price, 2),
        "cost_with_fee": round(cost_with_fee, 2),
        "net_income": round(net_income, 2),
        "profit": round(profit, 2),
        "roi": round(roi, 2),
        "float": float_condition,
        "stattrak": is_stattrak,
        "souvenir": is_souvenir
    }