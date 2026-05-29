from django.core.mail import send_mail
from django.core.mail import EmailMessage

from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.urls import reverse
from django.utils.http import urlsafe_base64_encode
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from django.contrib.auth.tokens import default_token_generator
from apps.account.models import Account


from django.conf import settings

MY_EMAIL = settings.EMAIL_HOST_USER
def send_email_to_user(subject, user_email, message):
    send_mail(
        subject,
        message,
        MY_EMAIL,
        [user_email],
        fail_silently=False,
    )

def send_two_factor_otp(user_email, first_name, otp):
    subject = "SmartCaf: Two-Factor Authentication Code"
    
    message = f"""
Hello {first_name},

Your One-Time Password (OTP) is: {otp}

This OTP is valid for 60 seconds.
Please do not share this code with anyone.

If you did not request this, please ignore this email.

Thanks,
Your Company Team
SmartCaf
"""

    send_mail(
        subject,
        message,
        MY_EMAIL,
        [user_email],
        fail_silently=False,
    )


def password_set_email(user, reset=False):
    email = user.email
    token = default_token_generator.make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    
    reset_link = reverse('password_reset_confirm', kwargs={'uidb64': uid, 'token': token})
    
    subject = 'Set your new password'
    if reset:
        subject = 'Password Reset Request'
        message = render_to_string('account/password_reset_email.html', {
        'user': user,
        'reset_link': f"https://banglapatenteacademy.org{reset_link}",
    })
    else:
        message = render_to_string('account/password_set_email.html', {
            'user': user,
            'reset_link': f"https://banglapatenteacademy.org{reset_link}",
        })
    
    # Send the email
    MY_EMAIL
    email_message = EmailMessage(
        subject,
        message,
        MY_EMAIL,
        [email],
    )
    email_message.content_subtype = 'html'
    email_message.send(fail_silently=False)





def send_admin_notification(notificaion):
    try:
        for user in Account.objects.filter(role="ADMIN"):
            return
            send_mail(
                f"Data updated",
                notificaion.message,
                MY_EMAIL,
                [user.email],
                fail_silently=False,
            )
    except:
        pass