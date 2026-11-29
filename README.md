# Django SMS Application

IT 120 – Integrative Programming and Technologies group assignment. The application will let a user compose an SMS, send it through an SMS provider, and see the result.

## Technologies

- Python 3.13 and Django 5.2 LTS
- SQLite for local development
- HTML/CSS for the SMS form
- PhilSMS or Twilio for SMS submission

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

## Configure PhilSMS for a Philippine test number

1. Create an account with [PhilSMS](https://philsms.com/). Its FAQ advertises five trial credits. Check your dashboard for available credits and an active Sender ID before sending.
2. Create or copy your API token from the dashboard and note the active Sender ID. See the [PhilSMS API documentation](https://app.philsms.com/developers/documentation).
3. In Git Bash, set the values in the same session as `DJANGO_SECRET_KEY`. Paste the token at the hidden prompt and press Enter.

```bash
export SMS_PROVIDER=philsms
export PHILSMS_SENDER_ID='your-active-sender-id'
read -rsp 'PhilSMS API token: ' PHILSMS_API_TOKEN
printf '\n'
export PHILSMS_API_TOKEN
python manage.py runserver
```

Use an authorized Philippine mobile number in the form `+639171234567` and send one short message. The app confirms submission, and the dashboard and recipient's phone can be used to verify delivery. The placeholder values in `.env.example` are a reference for the required variables.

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

Live delivery still needs to be verified using an authorized phone.

## Development status

The Django form supports submission to PhilSMS or Twilio using Python's standard library. Live sending requires the credentials and an active sender for the chosen provider.
