from django.conf import settings
from django.shortcuts import render
from django.utils.translation import gettext_lazy as _
from .models import ContactRequest


def _verify_hcaptcha(token, remote_ip=None):
    """Verifie le token hCaptcha cote serveur (RGCON02).

    Retourne (success: bool, score: float|None). En l'absence de cle
    secrete configuree (dev), la verification est ignoree.
    """
    if not settings.HCAPTCHA_SECRET_KEY:
        return True, None
    if not token:
        return False, None
    import requests
    try:
        resp = requests.post(
            "https://hcaptcha.com/siteverify",
            data={
                "secret": settings.HCAPTCHA_SECRET_KEY,
                "response": token,
                "remoteip": remote_ip or "",
            },
            timeout=10,
        )
        data = resp.json()
        return bool(data.get("success")), data.get("score")
    except (requests.RequestException, ValueError):
        return False, None


def index(request):
    """Page de contact (MF10)."""
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        organisation = request.POST.get("organisation", "")
        email = request.POST.get("email")
        request_type = request.POST.get("request_type")
        message = request.POST.get("message")
        captcha_token = request.POST.get("h-captcha-response", "")

        remote_ip = request.META.get("REMOTE_ADDR")
        captcha_ok, captcha_score = _verify_hcaptcha(captcha_token, remote_ip)

        if not captcha_ok:
            return render(
                request,
                "contact/index.html",
                {
                    "error": _("Verification anti-robot echouee. Merci de reessayer."),
                    "form_data": request.POST,
                },
            )

        ContactRequest.objects.create(
            full_name=full_name,
            organisation=organisation,
            email=email,
            request_type=request_type,
            message=message,
            captcha_token=captcha_token[:200],
            captcha_score=captcha_score,
            ip_address=remote_ip,
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:300],
        )
        return render(request, "contact/success.html")

    return render(request, "contact/index.html")
