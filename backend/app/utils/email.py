"""Email sending helper built on fastapi-mail. Used for password resets and price alerts."""

from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

from app.core.config import settings

mail_config = ConnectionConfig(
    MAIL_USERNAME=settings.SMTP_USER,
    MAIL_PASSWORD=settings.SMTP_PASSWORD,
    MAIL_FROM=settings.SMTP_FROM_EMAIL,
    MAIL_FROM_NAME=settings.SMTP_FROM_NAME,
    MAIL_PORT=settings.SMTP_PORT,
    MAIL_SERVER=settings.SMTP_HOST,
    MAIL_STARTTLS=True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True,
)

fast_mail = FastMail(mail_config)


async def send_password_reset_email(to_email: str, full_name: str, reset_token: str) -> None:
    reset_link = f"{settings.FRONTEND_URL}/reset-password?token={reset_token}"
    html = f"""
    <div style="font-family: sans-serif; max-width: 480px; margin: auto;">
      <h2>Reset your BuyBot password</h2>
      <p>Hi {full_name},</p>
      <p>We received a request to reset your password. Click the button below to
         choose a new one. This link expires in
         {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes.</p>
      <p>
        <a href="{reset_link}"
           style="background:#4F46E5;color:#fff;padding:12px 24px;border-radius:8px;
                  text-decoration:none;display:inline-block;">
          Reset Password
        </a>
      </p>
      <p>If you didn't request this, you can safely ignore this email.</p>
    </div>
    """
    message = MessageSchema(
        subject="Reset your BuyBot password",
        recipients=[to_email],
        body=html,
        subtype=MessageType.html,
    )
    await fast_mail.send_message(message)


async def send_price_drop_email(to_email: str, full_name: str, product_title: str, new_price: float, product_url: str) -> None:
    html = f"""
    <div style="font-family: sans-serif; max-width: 480px; margin: auto;">
      <h2>Price drop alert 🎉</h2>
      <p>Hi {full_name},</p>
      <p><strong>{product_title}</strong> just dropped to <strong>₹{new_price:,.2f}</strong>.</p>
      <p><a href="{product_url}">View the product</a></p>
    </div>
    """
    message = MessageSchema(
        subject=f"Price drop: {product_title}",
        recipients=[to_email],
        body=html,
        subtype=MessageType.html,
    )
    await fast_mail.send_message(message)
