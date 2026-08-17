import smtplib
from email.message import EmailMessage
from datetime import datetime, timedelta
import uuid

def send_interview_invite(candidate_name, candidate_email, score, hr_email, email_password):
    """
    Generates a calendar invite (.ics) and emails it to the candidate.
    """
    print(f"📧 Preparing invite for {candidate_name}...")

    # 1. Set the interview time (e.g., 3 days from now at 10:00 AM)
    start_time = datetime.utcnow() + timedelta(days=3)
    start_time = start_time.replace(hour=10, minute=0, second=0, microsecond=0)
    end_time = start_time + timedelta(hours=1)

    # Format dates for the .ics file (YYYYMMDDTHHMMSSZ)
    dtstart = start_time.strftime('%Y%m%dT%H%M%SZ')
    dtend = end_time.strftime('%Y%m%dT%H%M%SZ')
    now = datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')

    # 2. Generate the .ics Calendar Data
    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//HR Hiring Portal//EN
CALSCALE:GREGORIAN
METHOD:REQUEST
BEGIN:VEVENT
DTSTART:{dtstart}
DTEND:{dtend}
DTSTAMP:{now}
UID:{uuid.uuid4()}@hrportal.com
ORGANIZER;CN=HR Team:mailto:{hr_email}
ATTENDEE;CUTYPE=INDIVIDUAL;ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE;CN={candidate_name}:mailto:{candidate_email}
SUMMARY:Technical Interview: {candidate_name}
DESCRIPTION:Congratulations! Based on your AI screening score of {score}/100, we would like to invite you to an interview.\\n\\nPlease join this calendar event.
STATUS:CONFIRMED
SEQUENCE:0
BEGIN:VALARM
TRIGGER:-PT15M
ACTION:DISPLAY
DESCRIPTION:Reminder
END:VALARM
END:VEVENT
END:VCALENDAR"""

    # 3. Create the Email Message
    msg = EmailMessage()
    msg['Subject'] = f'Action Required: Interview Invitation for {candidate_name}'
    msg['From'] = hr_email
    msg['To'] = candidate_email
    
    email_body = f"""Hi {candidate_name},

Great news! Based on your excellent resume score of {score}/100, we are moving you forward to the interview stage.

I have attached a calendar invite for our technical discussion. Please accept the attached invite to add it to your calendar.

Best regards,
The HR Team"""
    
    msg.set_content(email_body)

    # 4. Attach the .ics file to the email
    msg.add_attachment(
        ics_content.encode('utf-8'),
        maintype='text',
        subtype='calendar',
        filename='invite.ics',
        params={'method': 'REQUEST'}
    )

    # 5. Send the Email via SMTP (using Gmail as an example)
    try:
        # NOTE: If using Outlook/Office365, use: smtplib.SMTP('smtp.office365.com', 587)
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(hr_email, email_password)
            smtp.send_message(msg)
        print(f"✅ Success! Calendar invite sent to {candidate_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False

# ============================================
# TEST IT OUT
# ============================================
if __name__ == "__main__":
    # Replace with your details to test!
    HR_SENDER_EMAIL = "shodhai17@gmail.com"
    # IMPORTANT: Do not use your normal password. Use an "App Password" (see instructions below)
    HR_APP_PASSWORD = "vlgc dmoj ktnk lqrf" 
    
    CANDIDATE_EMAIL = "your_personal_email_to_test@gmail.com"

    send_interview_invite(
        candidate_name="Jane Smith",
        candidate_email=CANDIDATE_EMAIL,
        score=92,
        hr_email=HR_SENDER_EMAIL,
        email_password=HR_APP_PASSWORD
    )