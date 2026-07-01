# import json
# import math
# from groq import Groq
# from django.conf import settings


# def calculate_distance(lat1, lon1, lat2, lon2):
#     R = 6371
#     lat1 = math.radians(float(lat1))
#     lon1 = math.radians(float(lon1))
#     lat2 = math.radians(float(lat2))
#     lon2 = math.radians(float(lon2))
#     dlat = lat2 - lat1
#     dlon = lon2 - lon1
#     a = (math.sin(dlat/2)**2 +
#          math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2)
#     c = 2 * math.asin(math.sqrt(a))
#     return round(R * c, 2)


# def find_best_volunteer(disaster):
#     from .models import Volunteer

#     volunteers = Volunteer.objects.filter(status='available')

#     if not volunteers.exists():
#         return None, "No available volunteers found", "N/A"

#     volunteer_list = []
#     for v in volunteers:
#         if (v.latitude and v.longitude and
#                 disaster.latitude and disaster.longitude):
#             distance = calculate_distance(
#                 disaster.latitude, disaster.longitude,
#                 v.latitude, v.longitude
#             )
#         else:
#             distance = 999

#         volunteer_list.append({
#             'id': v.id,
#             'name': v.name,
#             'skill': v.get_skill_display(),
#             'location': v.location,
#             'distance_km': distance,
#         })

#     prompt = f"""You are a disaster relief coordinator in Tamil Nadu.
#     Kindly share the required essentials for particular given disaster eg, milk, blanket as per disaster.

# DISASTER:
# - Type: {disaster.get_disaster_type_display()}
# - Location: {disaster.location}
# - Severity: {disaster.get_severity_display()}
# - Description: {disaster.description}
# - HelpingHands: required things daily essentials

# AVAILABLE VOLUNTEERS:
# {json.dumps(volunteer_list, indent=2)}

# Select the best volunteer. Reply ONLY in this JSON format:
# {{
#   "selected_volunteer_id": <id>,
#   "reason": "<short reason>",
#   "estimated_arrival_minutes": <number>
# }}"""

#     client = Groq(api_key=settings.GROQ_API_KEY)

#     try:
#         response = client.chat.completions.create(
#             model="llama-3.3-70b-versatile",   # Free model
#             messages=[{"role": "user", "content": prompt}],
#             max_tokens=300,
#             temperature=0.3,
#         )

#         result_text = response.choices[0].message.content.strip()
#         print(result_text)
#         result_text = result_text.replace('```json', '').replace('```', '').strip()
#         result = json.loads(result_text)

#         selected_id = result['selected_volunteer_id']
#         reason = result['reason']
#         arrival = result.get('estimated_arrival_minutes', 'N/A')

#         volunteer = Volunteer.objects.get(id=selected_id)

        
#         return volunteer, reason, arrival

#     except json.JSONDecodeError:
#         # Fallback - nearest volunteer
#         nearest = min(volunteer_list, key=lambda x: x['distance_km'])
#         volunteer = Volunteer.objects.get(id=nearest['id'])
#         return volunteer, "Nearest volunteer auto-selected", "N/A"

#     except Exception as e:
#         return None, f"Error: {str(e)}", "N/A"





import json
import math
from groq import Groq
from django.conf import settings


def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371
    lat1 = math.radians(float(lat1))
    lon1 = math.radians(float(lon1))
    lat2 = math.radians(float(lat2))
    lon2 = math.radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    )

    c = 2 * math.asin(math.sqrt(a))
    return round(R * c, 2)


def find_best_volunteer(disaster):
    from .models import Volunteer

    volunteers = Volunteer.objects.filter(status="available")

    if not volunteers.exists():
        return None, "No available volunteers found", "N/A", []

    volunteer_list = []

    for v in volunteers:
        if (
            v.latitude and v.longitude and
            disaster.latitude and disaster.longitude
        ):
            distance = calculate_distance(
                disaster.latitude,
                disaster.longitude,
                v.latitude,
                v.longitude,
            )
        else:
            distance = 999

        volunteer_list.append({
            "id": v.id,
            "name": v.name,
            "skill": v.get_skill_display(),
            "location": v.location,
            "distance_km": distance,
        })

    prompt = f"""
You are an expert Disaster Relief Coordinator in Tamil Nadu.

Your tasks:

1. Select the best volunteer considering:
   - Shortest distance
   - Suitable skill
   - Availability

2. Estimate arrival time.

3. Suggest the essential relief items required for the disaster.

Examples:

Cyclone:
- Blankets
- Milk
- Drinking Water
- Dry Food
- Torch
- Raincoat
- Power Bank

Flood:
- Rescue Boat
- Life Jackets
- Drinking Water
- Food Packets
- Blankets
- Medical Kit

Earthquake:
- Medical Kit
- Tents
- Blankets
- Drinking Water
- Food Packets
- Rescue Equipment

Fire:
- Burn Ointment
- Medical Kit
- Drinking Water
- Masks
- Blankets

Landslide:
- Excavation Tools
- Medical Kit
- Food Packets
- Drinking Water
- Blankets

DISASTER DETAILS

Type: {disaster.get_disaster_type_display()}
Location: {disaster.location}
Severity: {disaster.get_severity_display()}
Description: {disaster.description}

AVAILABLE VOLUNTEERS

{json.dumps(volunteer_list, indent=2)}

Reply ONLY in JSON.

{{
    "selected_volunteer_id": 1,
    "reason": "Nearest volunteer with suitable skill",
    "estimated_arrival_minutes": 20,
    "required_essentials": [
        "Blankets",
        "Milk",
        "Drinking Water"
    ]
}}
"""

    client = Groq(api_key=settings.GROQ_API_KEY)

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=500,
        )

        result_text = response.choices[0].message.content.strip()

        # Remove markdown if present
        result_text = (
            result_text.replace("```json", "")
            .replace("```", "")
            .strip()
        )

        result = json.loads(result_text)

        volunteer = Volunteer.objects.get(
            id=result["selected_volunteer_id"]
        )

        reason = result.get("reason", "")
        arrival = result.get("estimated_arrival_minutes", "N/A")
        essentials = result.get("required_essentials", [])


        print(arrival, essentials)
        return volunteer, reason, arrival

    except json.JSONDecodeError:
        nearest = min(
            volunteer_list,
            key=lambda x: x["distance_km"]
        )

        volunteer = Volunteer.objects.get(id=nearest["id"])

        return (
            volunteer,
            "Nearest volunteer auto-selected",
            "N/A",
            ["Food", "Water", "First Aid Kit"],
        )

    except Exception as e:
        return (
            None,
            f"Error: {str(e)}",
            "N/A",
            [],
        )