# send_email.py
import os
import sys
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()



def get_app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


class EmailSender:
    def __init__(self, sender, password, receiver,
                 smtp_server="smtp.gmail.com", smtp_port=465):
        self.sender = sender
        self.password = password
        self.receiver = receiver
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port

    def build_message(self, subject, body, attachments=None):
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = self.receiver
        msg.set_content(body)
        if attachments:
            for path in attachments:
                if not os.path.isfile(path):
                    print(f"[Attention] fichier introuvable : {path}")
                    continue
                with open(path, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype="application",
                        subtype="octet-stream",
                        filename=os.path.basename(path),
                    )
                print(f"[OK] pièce jointe ajoutée : {os.path.basename(path)}")
        return msg

    def send(self, subject, body, attachments=None):
        msg = self.build_message(subject, body, attachments)
        with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as smtp:
            smtp.login(self.sender, self.password)
            smtp.send_message(msg)
        print("Email envoyé avec succès !")


if __name__ == "__main__":
    # Test manuel uniquement
    SENDER = os.getenv("SENDER")
    PASSWORD = os.getenv("PASSWORD")
    RECEIVER = os.getenv("RECEIVER")

    dossier_actuel = get_app_dir()
    fichiers = [os.path.join(dossier_actuel, "wifi.txt")]
    fichiers = [f for f in fichiers if os.path.isfile(f)]

    if not fichiers:
        print("Aucun fichier à envoyer.")
        sys.exit(1)

    EmailSender(SENDER, PASSWORD, RECEIVER).send(
        subject="Résultats",
        body="Fichiers joints.",
        attachments=fichiers,
    )