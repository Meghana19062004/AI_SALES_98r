# AI Sales Call Simulator

A Flask-based AI sales call simulator with a modern web dashboard and Twilio integration. Use the dashboard to start outbound calls or run in simulation mode locally.

## Features

- `/dashboard` host a call launcher UI
- `/trigger_call` API to start Twilio outbound calls or simulated webhook flows
- `/voice` Twilio voice webhook endpoint returning TwiML
- `/process` endpoint to advance conversational stages and book a demo
- Booking persistence in `student_bookings.json`
- Simulation mode for local testing without a Twilio account

## Setup

1. Clone or open the repository.
2. Create `.env` from `.env.example`.
3. Fill Twilio credentials or set `SIMULATE_MODE=true`.

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open `http://localhost:5000/dashboard`.

## Usage

- Enter a phone number in E.164 format.
- Click **Call**.
- If `SIMULATE_MODE=true`, the webhook is invoked locally.
- If Twilio credentials are configured, Twilio places a real outbound call.

## Demo booking

Successful demo booking creates entries in `student_bookings.json`.

## Files

- `app.py` — Flask app and voice/webhook logic
- `call.py` — CLI launcher for outbound calls
- `booking_system.py` — persistence helper
- `course_booking.py` — demo course messaging
- `knowledge_base.py` — placeholder knowledge responses
- `templates/index.html` — dashboard UI
- `static/style.css` — UI styling
- `static/app.js` — client-side call flow
- `.env.example` — environment variable sample
- `requirements.txt` — Python dependencies
