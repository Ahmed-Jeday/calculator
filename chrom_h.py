from collections import Counter
import os
import sqlite3
from urllib.parse import urlparse


def history():
    data_path = os.path.join(
        os.path.expanduser("~"),
        "AppData",
        "Local",
        "Google",
        "Chrome",
        "User Data",
        "Default",
    )
    history_db = os.path.join(data_path, "history")

    # Chrome verrouille parfois la base s'il est ouvert :
    # il est plus sûr de copier 'history' vers un fichier temporaire avant connexion.
    conn = sqlite3.connect(history_db)
    cursor = conn.cursor()

    cursor.execute("SELECT url, visit_count FROM urls")
    results = cursor.fetchall()
    conn.close()

    domain_visits = Counter()
    for url, visit_count in results:
        domain = urlparse(url).netloc.lower()
        if domain.startswith("www."):
            domain = domain[4:]
        if domain:
            domain_visits[domain] += visit_count or 1

    with open("chrome1.txt", "w", encoding="utf-8") as f:
        for domain, count in domain_visits.most_common():
            f.write(f"{domain}: {count}\n")

if __name__ == "__main__":
    history()