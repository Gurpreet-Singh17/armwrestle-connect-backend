import math

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


from app.models.user import User

def find_nearby_users(current_user, users, max_distance=10):
    nearby = []

    for user in users:
        if user.id == current_user.id:
            continue

        distance = calculate_distance(
            current_user.latitude,
            current_user.longitude,
            user.latitude,
            user.longitude
        )

        if distance <= max_distance:
            nearby.append({
                "id": user.id,
                "name": user.name,
                "distance_km": round(distance, 2)
            })

    return nearby