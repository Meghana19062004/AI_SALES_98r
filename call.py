import argparse
import os
import time

import requests
from dotenv import load_dotenv
from twilio.rest import Client

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_FROM_NUMBER = os.getenv('TWILIO_FROM_NUMBER')
VOICE_WEBHOOK_URL = os.getenv('VOICE_WEBHOOK_URL', 'http://localhost:5000/voice')
SIMULATE_MODE = os.getenv('SIMULATE_MODE', 'false').strip().lower() in ('1', 'true', 'yes')


def get_twilio_client():
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        return None
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


def simulate_call(phone_number: str):
    call_sid = f"SIM-{int(time.time() * 1000)}"
    payload = {'CallSid': call_sid, 'From': phone_number, 'To': TWILIO_FROM_NUMBER or '+15005550006', 'stage': '1'}
    print(f'Simulating call to {phone_number} using webhook {VOICE_WEBHOOK_URL}')
    response = requests.post(VOICE_WEBHOOK_URL, data=payload, timeout=10)
    response.raise_for_status()
    print(f'Simulated call launched with sid {call_sid}')
    return call_sid


def place_real_call(phone_number: str):
    client = get_twilio_client()
    if not client:
        raise RuntimeError('Twilio credentials are not configured.')
    call = client.calls.create(to=phone_number, from_=TWILIO_FROM_NUMBER, url=VOICE_WEBHOOK_URL, method='POST')
    print(f'Real call placed with sid {call.sid}')
    return call.sid


def main():
    parser = argparse.ArgumentParser(description='Launch an outbound AI sales call.')
    parser.add_argument('phone_number', help='Destination phone number in E.164 format.')
    args = parser.parse_args()

    if SIMULATE_MODE:
        simulate_call(args.phone_number)
        return

    try:
        place_real_call(args.phone_number)
    except Exception as exc:
        print(f'Failed to launch call: {exc}')


if __name__ == '__main__':
    main()
