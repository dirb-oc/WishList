import requests
from datetime import datetime, timedelta

import re
from html import unescape

def extract_storage_gb(requirements_text: str):
    if not requirements_text:
        return None

    clean = re.sub(r"<.*?>", " ", unescape(requirements_text))

    matches = re.findall(r"(\d+(?:\.\d+)?)\s*GB", clean, re.IGNORECASE)

    if not matches:
        return None

    # Devuelve el MAYOR valor (normalmente el recomendado)
    return float(max(matches, key=float))

def get_max_discount_last_6_months(app_id: int):
    url = f"https://games-popularity.com/swagger/api/game/price/{app_id}"
    response = requests.get(url, timeout=10)

    if response.status_code != 200:
        return None

    data = response.json()
    history = data.get("history", [])

    if not history:
        return None

    six_months_ago = datetime.utcnow() - timedelta(days=180)
    prices = []

    for entry in history:
        price = entry.get("price")
        date_str = entry.get("added")

        if price is None or not date_str:
            continue

        date = datetime.fromisoformat(date_str.replace("Z", ""))

        if date >= six_months_ago and price > 0:
            prices.append(price)

    if len(prices) < 2:
        return None

    max_price = max(prices)
    min_price = min(prices)

    if max_price == 0:
        return None

    return round((1 - min_price / max_price) * 100, 2)


def get_steam_game_info(app_id: int):
    steam_url = "https://store.steampowered.com/api/appdetails"
    steam_params = {
        "appids": app_id,
        "cc": "co",
        "l": "es"
    }
    
    steam_response = requests.get(steam_url, params=steam_params, timeout=10)
    steam_data = steam_response.json()

    if not steam_data.get(str(app_id), {}).get("success"):
        raise Exception("No se pudo obtener información desde Steam")

    data = steam_data[str(app_id)]["data"]

    name = data.get("name", "Desconocido")
    release_info = data.get("release_date", {})
    release_date = release_info.get("date", "Desconocida")
    coming_soon = release_info.get("coming_soon", False)

    # --- ALMACENAMIENTO ---
    pc_req = data.get("pc_requirements", {})
    minimum_req = pc_req.get("minimum", "")
    recommended_req = pc_req.get("recommended", "")
    
    storage_rec = extract_storage_gb(recommended_req)
    storage_min = extract_storage_gb(minimum_req)

    # Prioridad: recomendado > mínimo
    storage_gb = storage_rec or storage_min



    # --- PRECIO STEAM ---
    price_cop = "No disponible"
    price_cop_value = None

    if data.get("is_free"):
        price_cop = "Gratis"
    else:
        price_info = data.get("price_overview")
        if price_info:
            price_cop_value = price_info["final"] / 100
            price_cop = f"${price_cop_value:,.0f} COP"

    # --- SI ES COMING SOON, CORTAR FLUJO ---
    if coming_soon:
        return {
            "nombre": name,
            "fecha_lanzamiento": release_date,
            "precio_cop": price_cop,
            "precio_cop_descuento": "No disponible (Coming Soon)",
            "proton_tier": "No disponible (Coming Soon)",
            "mayor_descuento_6m": "No disponible (Coming Soon)",
        }

    # --- PROTONDB ---
    proton_tier = "No disponible"
    proton_url = (
        f"https://protondb-community-api-04f42bc1742f.herokuapp.com/"
        f"api/games/{app_id}/summary"
    )

    try:
        proton_response = requests.get(proton_url, timeout=5)
        if proton_response.status_code == 200:
            proton_data = proton_response.json()
            proton_tier = proton_data.get("bestReportedTier", "Sin reportes")
    except requests.RequestException:
        proton_tier = "ProtonDB no responde"

    # --- DESCUENTO 6 MESES ---
    discount = get_max_discount_last_6_months(app_id)

    discount_str = f"{discount}%" if discount is not None else "No disponible"

    # --- PRECIO CON DESCUENTO (CALCULADO) ---
    discounted_price_cop = "No disponible"

    if price_cop_value is not None and discount is not None:
        discounted_value = price_cop_value * (1 - discount / 100)
        discounted_price_cop = f"${discounted_value:,.0f} COP"

    return {
        "nombre": name,
        "fecha_lanzamiento": release_date,
        "precio_cop": price_cop,
        "precio_cop_descuento": discounted_price_cop,
        "proton_tier": proton_tier,
        "mayor_descuento_6m": discount_str,
        "almacenamiento_gb": storage_gb
    }