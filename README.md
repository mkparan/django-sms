# Django SMS Application

IT 120 – Integrative Programming and Technologies

**Mark Kenth Paran** · Solo submission

I set up the Django project, built the SMS form, configured the SimGate connection, and tested the app with a paired Android phone. The form takes a recipient number and a message, validates both fields, and shows the result of submitting the SMS request.

The project uses Python 3.13, Django 5.2, SQLite, and HTML/CSS. SimGate is the provider I used for the live test.

## Set up on Windows

Open Git Bash in the project folder. If the virtual environment already exists, skip the first command.

```bash
py -3.13 -m venv venv
source venv/Scripts/activate
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` in the folder containing `manage.py`. Generate a Django secret key with the command below and copy the result into the `DJANGO_SECRET_KEY` field in `.env`.

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Configure SimGate

1. Install [SimGate Gateway](https://play.google.com/store/apps/details?id=app.simgate.gateway) on an Android phone with an active SIM that can send SMS.
2. [Pair the phone with SimGate](https://www.simgate.app/getting-started). After the dashboard shows the device is online, copy its Device ID and generate an API key.
3. Set these values in your local `.env` file.

```dotenv
SMS_PROVIDER=simgate
SIMGATE_API_KEY=your_api_key
SIMGATE_DEVICE_ID=your_device_id
```

Git ignores `.env`. Keep the example file and screenshots free of real credentials. If you've set provider variables in your shell before, open a fresh terminal so Django uses the values in `.env`.

## Run the app

With the virtual environment active, run:

```bash
python manage.py migrate
python manage.py runserver
```

Open [the SMS form](http://127.0.0.1:8000/). Enter an authorized recipient's number and a short message, then click **Send SMS**. For Philippine mobile numbers, the form accepts `09171234567` or `+639171234567` and sends the number to the provider in international format.

Django reports when the provider accepts the request. Check the recipient's phone to confirm delivery. SimGate can queue a request while the sending phone is offline. The sending SIM uses its regular SMS allowance or rates.

### Other providers

The app also supports PhilSMS and Twilio. To use one of them, set `SMS_PROVIDER` in `.env` and fill in the corresponding variables from `.env.example`. Each requires an account and a sender approved for the destination. The live test for this project used SimGate.

## Testing

```bash
python manage.py check
python manage.py test --verbosity 2
```

All nine automated tests passed. They simulate provider responses without sending an SMS. I also tested the form in the browser and confirmed that a real text arrived through SimGate.

| Case | Method | Result |
| --- | --- | --- |
| Valid number and message | Live SimGate test | The request was accepted and the text arrived on the receiving phone. |
| Empty number | Browser and automated test | The form marked the number as required. |
| Empty message | Browser and automated test | The form marked the message as required. |
| Invalid number | Browser and automated test | The form displayed an error before contacting the provider in the automated test. |
| Missing or incorrect credentials | Simulated missing settings and HTTP 401 | The form showed a configuration or authentication error without exposing the key. |
| Provider or network error | Simulated provider errors and a timeout | The form explained the problem and advised checking SimGate when submission could not be confirmed. |
| Successful provider response | Simulated HTTP 200 and 202 | The form confirmed submission and showed that delivery was pending confirmation. |
