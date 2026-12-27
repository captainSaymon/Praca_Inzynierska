import resend

from config import SMTP_KEY, OTP_TIME
from functions.SMTP.sketch import html


def send_smtp_otp(email: str, code: int):
  resend.api_key = SMTP_KEY

  params: resend.Emails.SendParams = {
    "from": "MovieCheck <onboarding@resend.dev>",
    "to": [email],
    "subject": "Weryfikacja konta",
    "html": html.format(code=code, OTP_TIME=OTP_TIME)
  }

  email = resend.Emails.send(params)