import os
import json
import requests

TOKEN = "MLY|29455618767435018|21bee8804c754e3c372b0d146b322601"
URL = "https://graph.mapillary.com/map_features"

# Группы знаков в Mapillary (начало object_value)
SIGN_PREFIXES = ("regulatory--", "warning--", "information--", "complementary--")


def bbox_around(lat, lon, half_size_deg=0.003):
    """Рамка вокруг точки: запад, юг, восток, север.
    Сторона должна быть меньше 0.01 градуса."""
    return (lon - half_size_deg, lat - half_size_deg,
            lon + half_size_deg, lat + half_size_deg)


def get_signs(lat, lon, half_size_deg=0.003):
    west, south, east, north = bbox_around(lat, lon, half_size_deg)
    params = {
        "fields": "id,object_value,object_type,geometry,aligned_direction,first_seen_at,last_seen_at",
        "bbox": f"{west},{south},{east},{north}",
        "limit": 2000,
    }
    headers = {"Authorization": f"OAuth {TOKEN}"}

    resp = requests.get(URL, params=params, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json().get("data", [])

    signs = []
    for f in data:
        value = f.get("object_value", "")
        if not value.startswith(SIGN_PREFIXES):
            continue  # пропускаем фонари, столбы и прочее, оставляем знаки
        
        lon_, lat_ = f["geometry"]["coordinates"]
        signs.append({
            "id": f["id"],
            "класс_mapillary": value,
            "широта": lat_,
            "долгота": lon_,
            "азимут": f.get("aligned_direction"),
            "впервые_замечен": f.get("first_seen_at"),
            "последний_раз_замечен": f.get("last_seen_at"),
        })
    return signs


if __name__ == "__main__":
    # 57.147795389582825 65.5506845708909
    LAT, LON = 57.147975, 65.550420
    signs = get_signs(LAT, LON)
    print(f"Найдено знаков: {len(signs)}")
    for s in signs[:10]:
        print(s["класс_mapillary"], s["широта"], s["долгота"])

    with open("signs_mapillary.json", "w", encoding="utf-8") as f:
        json.dump(signs, f, ensure_ascii=False, indent=2)