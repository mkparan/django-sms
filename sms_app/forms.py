from django import forms


class SmsForm(forms.Form):
    phone_number = forms.RegexField(
        regex=r"\A\+[1-9][0-9]{1,14}\Z",
        label="Recipient phone number",
        help_text="Include the country code, for example +639171234567.",
        error_messages={"invalid": "Enter a + followed by the country code and phone number."},
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
    )
    message = forms.CharField(
        label="Message",
        max_length=1600,
        widget=forms.Textarea(attrs={"rows": 5}),
    )
