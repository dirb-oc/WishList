import json
from collections import Counter

INPUT_FILE = "steam_games_data.json"

# Mapeo para promedio de tiers
TIER_SCORE = {
    "platinum": 5,
    "gold": 4,
    "silver": 3,
    "bronze": 2,
    "borked": 1
}

import re

def parse_price(value):
    """
    Convierte '$88,099 COP' o '$79.900 COP' → 88099 / 79900
    """
    if not value or "No disponible" in value or "Gratis" in value:
        return 0

    numbers = re.sub(r"[^\d]", "", value)
    return int(numbers) if numbers else 0

def has_discount(game):
    """
    Determina si un juego ha tenido descuento histórico
    """
    normal = parse_price(game.get("precio_cop"))
    discounted = game.get("precio_cop_descuento")

    if not discounted or "No disponible" in discounted:
        return False

    discounted_value = parse_price(discounted)
    return discounted_value > 0 and discounted_value < normal


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        games = json.load(f)

    total_games = 0
    coming_soon_count = 0

    total_price_no_discount = 0      # 1️⃣ total sin descuentos
    total_price_mixed = 0            # 2️⃣ total con y sin descuentos
    total_price_only_discount = 0    # 3️⃣ solo juegos con descuento

    no_discount_count = 0



    tier_counter = Counter()
    tier_scores = []

    for game in games:
        if "error" in game:
            continue

        total_games += 1

        # --- COMING SOON ---
        if "Coming Soon" in game.get("precio_cop_descuento", ""):
            coming_soon_count += 1
            continue
        
        normal_price = parse_price(game.get("precio_cop"))

        # Juegos sin precio (gratis o inválidos)
        if normal_price == 0:
            continue
        
        # 1️⃣ Total biblioteca SIN descuentos
        total_price_no_discount += normal_price

        # --- DESCUENTOS ---
        if has_discount(game):
            discounted_price = parse_price(game.get("precio_cop_descuento"))

            # 2️⃣ Total mixto
            total_price_mixed += discounted_price

            # 3️⃣ Total solo juegos con descuento
            total_price_only_discount += discounted_price
        else:
            # Juego estrenado SIN descuento
            no_discount_count += 1

            # 2️⃣ Total mixto usa precio normal
            total_price_mixed += normal_price




        # --- TIERS ---
        tier = game.get("proton_tier", "No disponible")
        tier_counter[tier] += 1

        if tier in TIER_SCORE:
            tier_scores.append(TIER_SCORE[tier])

    # --- PROMEDIO TIER ---
    tier_average = (
        round(sum(tier_scores) / len(tier_scores), 2)
        if tier_scores else "No disponible"
    )

    # --- OUTPUT ---
    print("\n📊 RESUMEN GENERAL")
    print("=" * 30)

    print(f"🎮 Cantidad de juegos: {total_games}")
    print(f"🚧 Juegos Coming Soon: {coming_soon_count}")
    print(f"Juegos SIN descuento histórico: {no_discount_count}")


    print("\n💰 PRECIOS")
    print(f"Total biblioteca SIN descuentos: ${total_price_no_discount:,.0f} COP")
    print(f"Total biblioteca MIXTO: ${total_price_mixed:,.0f} COP")
    print(f"Total SOLO juegos con descuento: ${total_price_only_discount:,.0f} COP")


    print("\n🐧 PROTONDB")
    print(f"Tier promedio: {tier_average}")

    print("\n📦 Distribución de Tiers:")
    for tier, count in tier_counter.items():
        print(f"  - {tier}: {count}")


if __name__ == "__main__":
    main()
