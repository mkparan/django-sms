import re

from django import forms


class SmsForm(forms.Form):
    phone_number = forms.CharField(
        label="Recipient phone number",
        max_length=16,
        help_text="Use a Philippine mobile number such as 09171234567, or include the country code, such as +639171234567.",
        widget=forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
    )
    message = forms.CharField(
        label="Message",
        max_length=1600,
        widget=forms.Textarea(attrs={"rows": 5}),
    )

    def clean_phone_number(self):
        phone_number = self.cleaned_data["phone_number"]
        if re.fullmatch(r"09[0-9]{9}", phone_number):
            return "+63" + phone_number[1:]
        if phone_number.startswith("+639") and not re.fullmatch(r"\+639[0-9]{9}", phone_number):
            raise forms.ValidationError("Enter a Philippine mobile number like +639171234567.")
        if not re.fullmatch(r"\+[1-9][0-9]{1,14}", phone_number):
            raise forms.ValidationError(
                "Enter a + followed by the country code and phone number, or an 11-digit Philippine mobile number."
            )
        return phone_number
