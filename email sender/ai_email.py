from mcp.server.fastmcp import FastMCP
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

load_dotenv()

email_address = os.getenv("email")
email_password = os.getenv("email_password")

mcp = FastMCP("Email sender server")

@mcp.tool("emailsender")
def send_email(to: str, subject: str, body: str):
    """Send an email to the specified recipient with the given subject and body."""
    print(f"📧 Sending an email to {to}")

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = email_address
    msg['To'] = to

    try:
        # Use SMTP_SSL for Gmail port 465
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(email_address, email_password)
            smtp.send_message(msg)

        return f"✅ Email sent successfully to {to}."
    except Exception as e:
        return f"❌ Failed to send email. Error: {str(e)}"


if __name__ == "__main__":
    # Run MCP server over stdio so the client can connect
    mcp.run(transport="stdio")
