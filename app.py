import os
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, redirect, render_template, request
from twilio.rest import Client
from twilio.twiml.voice_response import Gather, VoiceResponse

from booking_system import BookingSystem
from course_booking import CourseBooking
from knowledge_base import KnowledgeBase

load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_FROM_NUMBER = os.getenv('TWILIO_FROM_NUMBER')
VOICE_WEBHOOK_URL = os.getenv('VOICE_WEBHOOK_URL', 'http://localhost:5000/voice')
SIMULATE_MODE = os.getenv('SIMULATE_MODE', 'false').strip().lower() in ('1', 'true', 'yes')

bookings_file = Path('student_bookings.json')
booking_system = BookingSystem(bookings_file)
course_booking = CourseBooking()
knowledge_base = KnowledgeBase()

app = Flask(__name__, static_folder='static', template_folder='templates')
call_state = {}


def get_twilio_client():
    if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
        return None
    return Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


@app.route('/')
def index():
    return redirect('/dashboard')


@app.route('/dashboard')
def dashboard():
    return render_template('index.html')


@app.route('/bookings')
def bookings():
    return jsonify({'status': 'ok', 'bookings': booking_system.list_bookings()})


@app.route('/trigger_call', methods=['POST'])
def trigger_call():
    data = request.get_json(silent=True) or request.form
    phone_number = data.get('phone_number')
    if not phone_number:
        return jsonify({'status': 'error', 'message': 'Missing phone_number'}), 400

    if SIMULATE_MODE:
        call_sid = f"SIM-{int(time.time() * 1000)}"
        payload = {
            'CallSid': call_sid,
            'From': phone_number,
            'To': TWILIO_FROM_NUMBER or '+15005550006',
            'stage': '1',
        }
        try:
            requests.post(VOICE_WEBHOOK_URL, data=payload, timeout=5)
            return jsonify({'status': 'ok', 'message': 'Simulated call launched', 'call_sid': call_sid})
        except Exception as exc:
            return jsonify({'status': 'error', 'message': f'Failed to simulate webhook: {exc}'}), 500

    client = get_twilio_client()
    if not client:
        return jsonify({'status': 'error', 'message': 'Twilio credentials are not configured'}), 500

    try:
        call = client.calls.create(
            to=phone_number,
            from_=TWILIO_FROM_NUMBER,
            url=VOICE_WEBHOOK_URL,
            method='POST',
        )
        return jsonify({'status': 'ok', 'message': 'Twilio call initiated', 'call_sid': call.sid})
    except Exception as exc:
        print("TRIGGER CALL ERROR:",repr(exc))
        return jsonify({'status': 'error', 'message': str(exc)}), 500


@app.route('/voice', methods=['GET', 'POST'])
def voice():
    call_sid = request.values.get('CallSid') or f"SIM-{int(time.time() * 1000)}"
    from_number = request.values.get('From', '')
    stage = request.values.get('stage', '1')
    state = call_state.setdefault(call_sid, {'from': from_number, 'stage': '1', 'booking': {}})
    state['from'] = from_number

    response = VoiceResponse()
    if stage == '1':
        gather = Gather(num_digits=1, action='/process?stage=1', method='POST', timeout=7)
        gather.say('Hello from AI Sales. Press 1 for a course overview. Press 2 to book a live demo.', voice='alice')
        response.append(gather)
        response.say('We did not receive your response. Goodbye.', voice='alice')
        response.hangup()
        return str(response)

    response.say('Thank you for calling AI Sales. Goodbye.', voice='alice')
    response.hangup()
    return str(response)


@app.route('/process', methods=['POST'])
def process():
    stage = request.args.get('stage', '1')
    call_sid = request.values.get('CallSid') or request.form.get('CallSid') or f"SIM-{int(time.time() * 1000)}"
    digits = request.values.get('Digits', '').strip()
    state = call_state.setdefault(call_sid, {'from': request.values.get('From', ''), 'stage': '1', 'booking': {}})
    response = VoiceResponse()

    if stage == '1':
        if digits == '1':
            response.say(course_booking.describe_course(), voice='alice')
            gather = Gather(num_digits=1, action='/process?stage=2', method='POST', timeout=7)
            gather.say('Press 1 to book a demo. Press 2 to repeat the course overview.', voice='alice')
            response.append(gather)
            response.say('No input received. Goodbye.', voice='alice')
            response.hangup()
            return str(response)
        if digits == '2':
            response.say('Great. To book a demo, press 1 now.', voice='alice')
            gather = Gather(num_digits=1, action='/process?stage=2', method='POST', timeout=7)
            response.append(gather)
            response.say('No input received. Goodbye.', voice='alice')
            response.hangup()
            return str(response)

        response.say('Sorry, I did not understand that input.', voice='alice')
        response.redirect('/voice?stage=1')
        return str(response)

    if stage == '2':
        if digits == '1':
            state['booking']['course'] = course_booking.default_course_name()
            state['booking']['phone'] = state.get('from', request.values.get('From', 'unknown'))
            state['booking']['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S')
            booking_system.add_booking(state['booking'])
            response.say('Your demo has been booked. We will contact you shortly. Goodbye.', voice='alice')
            response.hangup()
            return str(response)

        response.say('Okay, no problem. If you want to book later, call us again. Goodbye.', voice='alice')
        response.hangup()
        return str(response)

    response.say('An error occurred while processing the call. Goodbye.', voice='alice')
    response.hangup()
    return str(response)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
