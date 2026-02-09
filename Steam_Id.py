import json
import time

from WishList.Wish import get_steam_game_info

# IDs en el formato que indicas
APP_IDS = [
7940, 8000, 8980, 9010, 10090, 12150, 19680, 21090, 32430, 35140, 55150, 202970, 203160, 213670, 234080, 274170, 387290, 388860, 424840, 460950, 474960, 683320, 847370, 866570, 894020, 954740, 990380, 1029690, 1123050, 1259420, 1328350, 1359980, 1671210, 1676130, 1693980, 1740720, 1757350, 1790600, 1790930, 1845250, 1903340, 2005010, 2050650, 2101960, 2183900, 2215200, 2340970, 2376260, 2523720, 2717880, 3240220, 3292470, 3489700, 3618520, 1145360, 1017900, 1313140, 774361, 504230, 1229490, 1809540, 1378990, 1092790, 570940, 362890, 4500, 1245620, 201810, 612880, 15100, 524220, 241930, 814380, 1174180, 214490, 1670870, 1151640, 480490, 418370, 1196590, 1659420, 1551360, 1328670, 601150, 287700, 1593500, 2215430, 1244090, 1887840, 12200, 13600, 17470, 250900, 282140, 413150, 631510, 668580, 803330, 1522160, 1627720, 2552430, 20920, 108710, 205100, 553420, 606150, 1030840, 1817070, 1895880, 2416450, 782330, 964800, 1091500, 2358720, 2124490, 2617870, 2668510, 883710, 1888930, 482400, 2067820, 2751000, 311690, 1715130, 2379780, 1583230
]

OUTPUT_FILE = "steam_games_data.json"


def process_games(app_ids):
    results = []

    for app_id in app_ids:
        print(f"Procesando AppID: {app_id}...")
        try:
            info = get_steam_game_info(app_id)
            info["app_id"] = app_id  # útil para referencia
            results.append(info)

            # Pausa corta para no abusar de las APIs
            time.sleep(1)

        except Exception as e:
            print(f"Error con AppID {app_id}: {e}")
            results.append({
                "app_id": app_id,
                "error": str(e)
            })

    return results


if __name__ == "__main__":
    data = process_games(APP_IDS)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"\n✅ Datos guardados en {OUTPUT_FILE}")
