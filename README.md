# Django SMS Application

IT 120 – Integrative Programming and Technologies group assignment. The application will let a user compose an SMS, send it through an SMS provider, and see the result.

## Technologies

- Python 3.13 and Django 5.2 LTS
- SQLite for local development
- HTML/CSS for the SMS form
- SimGate, PhilSMS, or Twilio for SMS submission

## Local setup on Windows

### PowerShell

Open PowerShell in the project folder. For a fresh checkout, create the virtual environment and install the dependencies.

```powershell
py -3.13 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

In each new PowerShell session, set a local Django secret key, check the project, and start Django. The key is generated for that session. The migration command creates the local SQLite database and applies any pending migrations.

```powershell
$env:DJANGO_SECRET_KEY = .\venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"
.\venv\Scripts\python.exe manage.py check
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py runserver
```

### Git Bash

Open Git Bash in the project folder. For a fresh checkout, create the virtual environment. If `venv/` already exists, skip the first command.

```bash
py -3.13 -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
```

With the virtual environment active, run these commands in each new Git Bash session.

```bash
export DJANGO_SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
python manage.py check
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ to see the SMS form. Press Ctrl+C to stop the server.

## Configure SimGate with an Android phone

1. Install [SimGate Gateway from Google Play](https://play.google.com/store/apps/details?id=app.simgate.gateway) on an Android phone with an active SIM that can send SMS.
2. Follow the [SimGate setup guide](https://www.simgate.app/getting-started) to pair the phone, verify it is online, and generate an API key. Copy the Device ID shown for that phone.
3. Open the private `.env` file next to `manage.py`. Keep your existing Django secret key and set these values.

```dotenv
SMS_PROVIDER=simgate
SIMGATE_API_KEY=your_api_key
SIMGATE_DEVICE_ID=your_paired_device_id
```

Restart Django from a fresh terminal. Use the form to send one short message to an authorized test number. For Philippine mobiles, the form accepts both `09171234567` and `+639171234567` and sends the number in international format. Check the receiving phone to confirm delivery. SimGate can accept a request while the sending phone is offline and send it when the phone reconnects. The phone sends from its own number and uses its carrier's SMS allowance or rates.

## Configure PhilSMS for a Philippine test number

1. Create an account with [PhilSMS](https://philsms.com/). Its FAQ advertises five trial credits. Check your dashboard for available credits and an active Sender ID before sending.
2. Create or copy your API token from the dashboard and note the active Sender ID. See the [PhilSMS API documentation](https://app.philsms.com/developers/documentation).
3. Open the private `.env` file next to `manage.py` in your editor. If it doesn't exist, copy `.env.example` to `.env` and set `DJANGO_SECRET_KEY` to a local key generated with `python -c "import secrets; print(secrets.token_urlsafe(50))"`.
4. In `.env`, set `SMS_PROVIDER=philsms`, paste your token after `PHILSMS_API_TOKEN=`, and enter the exact active Sender ID after `PHILSMS_SENDER_ID=`. Save the file and restart Django.

Git ignores `.env`. Keep `.env.example` free of real credentials. Existing shell environment variables take precedence over `.env`, so use a fresh terminal if you previously exported provider settings.

Use an authorized Philippine mobile number in the form `+639171234567` and send one short message. The app confirms submission, and the dashboard and recipient's phone can be used to verify delivery.

## Configure Twilio for local development

1. In the [Twilio Console](https://console.twilio.com/), copy your Account SID. Follow [Twilio's API key guide](https://www.twilio.com/docs/iam/api-keys/keys-in-console) to create a US-region Standard API key. Save the key SID and secret privately.
2. Set up a sender approved for your destination. For Philippine mobile numbers, Twilio requires a [registered alphanumeric Sender ID](https://www.twilio.com/en-us/guidelines/ph/sms). Alphanumeric senders require a paid account. Check eligibility and sender approval before paying for the group demo.
3. In Git Bash, set the following variables in the same session as `DJANGO_SECRET_KEY`. The secret prompt hides input and keeps the value out of shell history.

```bash
export SMS_PROVIDER=twilio
export TWILIO_ACCOUNT_SID='your-account-sid'
export TWILIO_API_KEY_SID='your-api-key-sid'
export TWILIO_FROM='your-approved-sender'
read -rsp 'Twilio API key secret: ' TWILIO_API_KEY_SECRET
printf '\n'
export TWILIO_API_KEY_SECRET
python manage.py runserver
```

Keep the server on localhost for the group demo. Enter an authorized recipient's number in international format and send one message. The form confirms submission to Twilio. Use Twilio's Messaging Logs and the recipient's phone to verify delivery.

## Testing

With the virtual environment active and `DJANGO_SECRET_KEY` set, run `python manage.py check` and `python manage.py test`. The tests use simulated HTTP responses to cover submission to each provider, provider errors, and invalid or missing input without spending credits.

Live SimGate sending was verified by the project owner using a paired Android phone. The app reports submission to the provider. Confirm delivery on the receiving phone.

## Development status

The Django form supports submission to SimGate, PhilSMS, or Twilio using Python's standard library. Live sending requires the credentials and a working sender for the chosen provider.
