import json
from os import environ
from unittest.mock import patch
from urllib.parse import parse_qs

from django.test import SimpleTestCase
from django.urls import reverse


class SmsSubmissionTests(SimpleTestCase):
    def setUp(self):
        self.url = reverse("sms_app:compose")
        self.data = {"phone_number": "+639171234567", "message": "Group demo & review"}

    @patch.dict(environ, {
        "SMS_PROVIDER": "twilio",
        "TWILIO_ACCOUNT_SID": "AC" + "0" * 32,
        "TWILIO_API_KEY_SID": "SK" + "0" * 32,
        "TWILIO_API_KEY_SECRET": "mock-secret",
        "TWILIO_FROM": "GroupDemo",
    })
    @patch("sms_app.services.HTTPSConnection")
    def test_submission_redirects_and_refresh_does_not_resend(self, connect):
        connection = connect.return_value
        connection.getresponse.return_value.__enter__.return_value.status = 201

        response = self.client.post(self.url, self.data, follow=True)
        self.assertRedirects(response, self.url)
        self.assertContains(response, "Delivery is pending confirmation.")
        self.client.get(self.url)
        connection.request.assert_called_once()
        self.assertEqual(parse_qs(connection.request.call_args.kwargs["body"]), {
            "To": [self.data["phone_number"]],
            "From": ["GroupDemo"],
            "Body": [self.data["message"]],
        })

    @patch.dict(environ, {"SMS_PROVIDER": "twilio", "TWILIO_API_KEY_SECRET": ""})
    @patch("sms_app.services.HTTPSConnection")
    def test_missing_credentials_do_not_send(self, connect):
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "SMS sending is unavailable")
        connect.assert_not_called()

    @patch.dict(environ, {"SMS_PROVIDER": "simgate"})
    @patch("sms_app.services.HTTPSConnection")
    def test_missing_simgate_configuration_does_not_send(self, connect):
        for key, device in (("", "mock-device"), ("mock-key", "")):
            with self.subTest(missing="API key" if not key else "Device ID"):
                with patch.dict(environ, {"SIMGATE_API_KEY": key, "SIMGATE_DEVICE_ID": device}):
                    response = self.client.post(self.url, self.data)
                self.assertContains(response, "Add SIMGATE_API_KEY and SIMGATE_DEVICE_ID")
                self.assertNotContains(response, "mock-key")
        connect.assert_not_called()

    @patch("sms_app.views.submit_sms")
    def test_invalid_phone_number_does_not_send(self, submit):
        for number, feedback in (
            ("0917123456", "Enter a + followed by the country code"),
            ("+63917123456", "Enter a Philippine mobile number"),
            ("+63abc", "Enter a + followed by the country code"),
        ):
            with self.subTest(number=number):
                response = self.client.post(self.url, {**self.data, "phone_number": number})
                self.assertContains(response, feedback)
        submit.assert_not_called()

    @patch.dict(environ, {
        "SMS_PROVIDER": "philsms",
        "PHILSMS_API_TOKEN": "mock-token",
        "PHILSMS_SENDER_ID": "GroupDemo",
    })
    @patch("sms_app.services.HTTPSConnection")
    def test_philsms_submission(self, connect):
        connection = connect.return_value
        upstream = connection.getresponse.return_value.__enter__.return_value
        upstream.status = 200
        upstream.read.return_value = b'{"status":"success","data":{"uid":"demo"}}'

        response = self.client.post(self.url, self.data, follow=True)

        self.assertRedirects(response, self.url)
        self.assertContains(response, "Delivery is pending confirmation.")
        connect.assert_called_once_with("app.philsms.com", timeout=10)
        request = connection.request.call_args
        self.assertEqual(request.args, ("POST", "/api/v3/sms/send"))
        self.assertEqual(request.kwargs["headers"]["Authorization"], "Bearer mock-token")
        self.assertEqual(json.loads(request.kwargs["body"]), {
            "recipient": "639171234567",
            "sender_id": "GroupDemo",
            "type": "plain",
            "message": self.data["message"],
        })

    @patch.dict(environ, {
        "SMS_PROVIDER": "philsms",
        "PHILSMS_API_TOKEN": "mock-token",
        "PHILSMS_SENDER_ID": "GroupDemo",
    })
    @patch("sms_app.services.HTTPSConnection")
    def test_philsms_rejection_and_timeout(self, connect):
        connection = connect.return_value
        upstream = connection.getresponse.return_value.__enter__.return_value
        upstream.status = 200
        upstream.read.return_value = b'{"status":"error","message":"private diagnostic"}'
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "PhilSMS rejected the request.")
        self.assertNotContains(response, "private diagnostic")

        connection.getresponse.side_effect = TimeoutError
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "Could not confirm submission.")

    @patch("sms_app.views.submit_sms")
    def test_empty_fields_do_not_send(self, submit):
        for field, value in (("phone_number", ""), ("message", " ")):
            with self.subTest(field=field):
                response = self.client.post(self.url, {**self.data, field: value})
                self.assertFormError(response.context["form"], field, "This field is required.")
        submit.assert_not_called()

    @patch.dict(environ, {
        "SMS_PROVIDER": "simgate",
        "SIMGATE_API_KEY": "mock-key",
        "SIMGATE_DEVICE_ID": "mock-device",
    })
    @patch("sms_app.services.HTTPSConnection")
    def test_simgate_accepts_online_and_queued_requests(self, connect):
        connection = connect.return_value
        upstream = connection.getresponse.return_value.__enter__.return_value
        for status, queued in ((200, False), (202, True)):
            with self.subTest(status=status):
                upstream.status = status
                upstream.read.return_value = json.dumps({
                    "success": True, "messageId": "mock-message", "queued": queued,
                }).encode()
                data = {**self.data, "phone_number": "09171234567"}
                response = self.client.post(self.url, data, follow=True)
                self.assertContains(
                    response,
                    "Submitted to the SMS provider. Delivery is pending confirmation.",
                )

        connect.assert_called_with("api.simgate.app", timeout=10)
        request = connection.request.call_args
        self.assertEqual(request.args, ("POST", "/v1/sms/send"))
        self.assertEqual(request.kwargs["headers"]["x-api-key"], "mock-key")
        self.assertEqual(json.loads(request.kwargs["body"]), {
            "deviceId": "mock-device",
            "phoneNumber": self.data["phone_number"],
            "message": self.data["message"],
        })

    @patch.dict(environ, {
        "SMS_PROVIDER": "simgate",
        "SIMGATE_API_KEY": "mock-key",
        "SIMGATE_DEVICE_ID": "mock-device",
    })
    @patch("sms_app.services.HTTPSConnection")
    def test_simgate_explains_provider_errors(self, connect):
        connection = connect.return_value
        upstream = connection.getresponse.return_value.__enter__.return_value
        for status, feedback in (
            (401, "SimGate rejected the API key."),
            (403, "Check your account permissions and remaining SMS quota."),
            (404, "SimGate could not find the device."),
            (429, "Wait a moment before trying again."),
        ):
            with self.subTest(status=status):
                upstream.status = status
                response = self.client.post(self.url, self.data)
                self.assertContains(response, feedback)
                self.assertNotContains(response, "mock-key")

        upstream.status = 200
        upstream.read.return_value = b"invalid JSON"
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "Could not confirm submission.")

        connection.getresponse.side_effect = TimeoutError
        response = self.client.post(self.url, self.data)
        self.assertContains(response, "Check SimGate before retrying.")
