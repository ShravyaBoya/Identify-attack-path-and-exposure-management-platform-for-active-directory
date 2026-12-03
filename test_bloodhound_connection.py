from app.integrations.bloodhound_client import BloodHoundClient
import requests

client = BloodHoundClient()

try:
    result = client.get_available_domains()
    print("Connection successful!")
    print("Response type:", type(result).__name__)
except requests.HTTPError as exc:
    print("HTTP status:", exc.response.status_code)
    print("Server response:", exc.response.text[:1000])
except Exception as exc:
    print("Error:", type(exc).__name__, str(exc))
