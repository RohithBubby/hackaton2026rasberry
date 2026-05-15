import requests

BACKEND_URL = "http://YOUR_PC_IP:8000/session"


def send_session(data):

    try:

        response = requests.post(
            BACKEND_URL,
            json=data,
            timeout=5
        )

        print("SESSION SENT:", response.status_code)

    except Exception as e:

        print("BACKEND ERROR:", e)
