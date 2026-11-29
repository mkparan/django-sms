from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import SmsForm
from .services import submit_sms


@require_http_methods(["GET", "HEAD", "POST"])
def compose_sms(request):
    if request.method == "POST":
        form = SmsForm(request.POST)
        if form.is_valid():
            error = submit_sms(form.cleaned_data["phone_number"], form.cleaned_data["message"])
            if error is None:
                messages.success(request, "Submitted to the SMS provider. Delivery is pending confirmation.")
                return redirect("sms_app:compose")
            form.add_error(None, error)
    else:
        form = SmsForm()

    return render(request, "sms_app/compose.html", {"form": form})
