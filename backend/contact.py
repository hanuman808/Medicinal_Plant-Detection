from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from backend.database import contacts_collection

from email.message import EmailMessage
from datetime import datetime
import smtplib
import ssl
import os

router = APIRouter()


# ==========================
# Contact Model
# ==========================

class Contact(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str


# ==========================
# Load Email Credentials
# ==========================

EMAIL = os.getenv("EMAIL_USER")
PASSWORD = os.getenv("EMAIL_PASS")

print("=" * 50)
print("EMAIL :", EMAIL)
print("PASSWORD LOADED :", "YES" if PASSWORD else "NO")
print("=" * 50)


# ==========================
# Contact API
# ==========================

@router.post("/contact")
async def contact(data: Contact):

    try:

        # Check Environment Variables
        if not EMAIL or not PASSWORD:
            raise HTTPException(
                status_code=500,
                detail="EMAIL_USER or EMAIL_PASS not found in .env"
            )

        # ==========================
        # Save Contact to MongoDB
        # ==========================

        contacts_collection.insert_one({
            "name": data.name,
            "email": data.email,
            "subject": data.subject,
            "message": data.message,
            "createdAt": datetime.utcnow()
        })

        # ==========================
        # SMTP Configuration
        # ==========================

        context = ssl.create_default_context()

        # ==========================
        # Send Email to Admin
        # ==========================

        admin = EmailMessage()

        admin["Subject"] = f"New Contact Form - {data.subject}"
        admin["From"] = EMAIL
        admin["To"] = EMAIL

        admin.set_content(f"""
New Contact Form Submission

Name:
{data.name}

Email:
{data.email}

Subject:
{data.subject}

Message:
{data.message}

Submitted At:
{datetime.utcnow()}
""")

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.starttls(context=context)
            smtp.login(EMAIL, PASSWORD)
            smtp.send_message(admin)

        # ==========================
        # Send Confirmation Email
        # ==========================

        reply = EmailMessage()

        reply["Subject"] = "HerbAI - We Received Your Message"
        reply["From"] = EMAIL
        reply["To"] = data.email

        reply.set_content(f"""
Hello {data.name},

Thank you for contacting HerbAI.

We have successfully received your message.

Subject:
{data.subject}

Our support team will contact you shortly.

Regards,

HerbAI Team
""")

        with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
            smtp.starttls(context=context)
            smtp.login(EMAIL, PASSWORD)
            smtp.send_message(reply)

        return {
            "success": True,
            "message": "Your message has been sent successfully."
        }

    except HTTPException:
        raise

    except smtplib.SMTPAuthenticationError as e:

        print("SMTP ERROR CODE:", e.smtp_code)
        print("SMTP ERROR MESSAGE:", e.smtp_error)

        raise HTTPException(
            status_code=500,
            detail=f"SMTP Authentication Failed: {e.smtp_error.decode()}"
        )

    except smtplib.SMTPException as e:

        print("SMTP Exception:", str(e))

        raise HTTPException(
            status_code=500,
            detail=f"SMTP Error: {str(e)}"
        )

    except Exception as e:

        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )