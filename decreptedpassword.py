import os
import sys
import shutil
import sqlite3
import tempfile
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def get_chrome_user_data_path():
    """Retourne le chemin du dossier 'User Data' de Chrome selon l'OS."""
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser(r"~\AppData\Local")
        return os.path.join(base, "Google", "Chrome", "User Data")
    elif sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/Google/Chrome")
    else:  # linux
        return os.path.expanduser("~/.config/google-chrome")


def list_profiles(user_data_path):
    """Retourne la liste des dossiers de profils Chrome contenant 'Login Data'."""
    profiles = []
    if not os.path.isdir(user_data_path):
        return profiles
    for name in os.listdir(user_data_path):
        p = os.path.join(user_data_path, name)
        if os.path.isdir(p) and os.path.isfile(os.path.join(p, "Login Data")):
            profiles.append(p)
    return profiles


def decrypt_chrome_passwords():
    # --- 1. Récupérer la clé ---
    if getattr(sys, "frozen", False):
        dossier_actuel = os.path.dirname(sys.executable)
    else:
        dossier_actuel = os.path.dirname(os.path.abspath(__file__))

    cle_path = os.path.join(dossier_actuel, "cle.txt")
    if not os.path.exists(cle_path):
        print("Erreur : La clé n'a pas encore été générée.")
        return

    with open(cle_path, "r") as f:
        v20_master_key = bytes.fromhex(f.read().strip())

    cipher = AESGCM(v20_master_key)

    # --- 2. Trouver tous les profils ---
    user_data_path = get_chrome_user_data_path()
    profiles = list_profiles(user_data_path)
    print("nombre de profiles trouves",len(profiles))
    if not profiles:
        print(f"Aucun profil Chrome trouvé dans : {user_data_path}")
        return

    chemin_fichier = os.path.join(dossier_actuel, "mots_de_passe.txt")

    with open(chemin_fichier, "w", encoding="utf-8") as fichier:
        for profile_path in profiles:
            profile_name = os.path.basename(profile_path)
            fichier.write(f"\n===== Profil : {profile_name} =====\n\n")
            login_db_path = os.path.join(profile_path, "Login Data")

            try:
                # Copie dans un dossier temporaire pour éviter le verrou de Chrome
                with tempfile.TemporaryDirectory() as tmp:
                    tmp_db = os.path.join(tmp, "LoginData")
                    shutil.copy2(login_db_path, tmp_db)
                    con = sqlite3.connect(f"file:{tmp_db}?mode=ro", uri=True)
                    cur = con.cursor()
                    cur.execute(
                        "SELECT origin_url, username_value, "
                        "CAST(password_value AS BLOB) FROM logins;"
                    )
                    rows = cur.fetchall()
                    con.close()
            except Exception as e:
                fichier.write(f"[Erreur lecture profil {profile_name}] {e}\n")
                continue

            for origin_url, username, enc in rows:
                if not enc:
                    continue
                if enc[:3] == b"v20":
                    try:
                        iv = enc[3:15]
                        ciphertext = enc[15:-16]
                        tag = enc[-16:]
                        password = cipher.decrypt(iv, ciphertext + tag,  None).decode("utf-8")
                        fichier.write(f"Site: {origin_url}\n")
                        fichier.write(f"  Utilisateur: {username}\n")
                        fichier.write(f"  Mot de passe: {password}\n")
                        fichier.write("-" * 40 + "\n")
                    except Exception as e:
                        fichier.write(f"Échec v20 {origin_url} / {username}: {e}\n")
                elif enc[:3] == b"v10":
                    # Ancien format DPAPI : non déchiffrable ici
                    fichier.write(f"[v10 ignoré] {origin_url} / {username}\n")


if __name__ == "__main__":
    from decreptedkey import main
    main()
    print("Démarrage du déchiffrement des mots de passe Chrome...")
    decrypt_chrome_passwords()
    print("Terminé ! Vérifie mots_de_passe.txt")