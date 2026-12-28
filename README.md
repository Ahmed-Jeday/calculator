#lien de video https://drive.google.com/file/d/1sw1mGT4IPzHVK3z4TlJ4HqtPkLdULEY7/view
# README — Calculatrice Piégée (Mini-projet P4)

## 1. Informations générales

- **Projet** : P4 — Cheval de Troie déguisé en calculatrice (`calculator.exe`)
- **Nom** : Ahmed Jeday
- **Cours** : Sécurité Informatique — 3LI ESSTHS — 2026/2027
- **Responsable** : Ala Eddine KHARRAT

- **Langage / technologies** : Python 3.11+, PyInstaller, ctypes (DPAPI), pycryptodome (AES-GCM), sqlite3, `netsh`

## 2. Sujet et objectif

Le projet consiste à développer un exécutable qui se présente à l'utilisateur comme une
calculatrice fonctionnelle, mais qui collecte en arrière-plan les données sensibles de la
machine hôte : profils Wi-Fi et clés en clair, identifiants enregistrés dans Chrome et
historique de navigation.

**Entrée** : aucune saisie utilisateur requise ; le programme s'exécute sur une session
Windows déjà ouverte et exploite les artefacts présents sur le poste
(`%LOCALAPPDATA%\Google\Chrome\User Data\...`).

**Sortie** : un rapport texte affiché en console et écrit sur disque, listant pour chaque
enregistrement l'origine, l'identifiant et le mot de passe déchiffré en hexadécimal.

**Contrainte principale** : [à préciser — voir section 9] ex. exécution silencieuse, pas
d'invite UAC, temps total sous [X] secondes, taille de l'exécutable < [Y] Mo.

## 3. Prérequis

- Windows 10/11 (testé sur [11]) ;
- Python 3.11+ avec `pycryptodome`, `pyinstaller` ;
- **Chrome** installé, profil utilisateur déjà connecté avec des identifiants enregistrés ;
- **au moins un profil Wi-Fi** enregistré sur le poste ;
- droits : session utilisateur standard suffisante pour le profil courant ;
  `netsh wlan show profiles ... key=clear` et le déchiffrement DPAPI **à froid** exigent
  en plus un jeton **SYSTEM** (voir §6) ;
- aucun port réseau utilisé : l'outil est purement local ;
- fichier de configuration optionnel : [`config.json` — liste des artefacts à collecter].

## 4. Architecture

```
## Organisation du code

```text
.
├── .github/                  # Workflows ou configuration GitHub
├── .venv/                    # Environnement virtuel Python (non versionné)
├── build/                    # Fichiers générés par le build (non versionné)
├── dist/                     # Exécutables générés par le build (non versionné)
├── __pycache__/              # Cache Python (non versionné)
├── .env                      # Variables d'environnement (non versionné)
├── .gitignore                # Fichiers ignorés par Git
├── README.md                 # Documentation du projet
├── ShadowCalc.spec           # Configuration PyInstaller pour générer l'exécutable
├── commande.txt              # Commandes utiles / exemples de lancement
├── calculatrice.py           # Logique de la calculatrice
├── chrom_h.py                # Module lié à l'historique Chrome
├── cle.py                    # Gestion des clés
├── decryptedkey.py           # Déchiffrement des clés
├── decryptedpassword.py      # Déchiffrement des mots de passe
├── send_mail.py              # Envoi d'e-mail
├── version1.py               # Première version du programme principal
├── version_thread.py         # Version multithread du programme
└── wifi.py                   # Module lié au Wi-Fi

## 5. Installation

```powershell
git clone [lien]
cd [dossier]
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Compilation du leurre :

```powershell

python -m PyInstaller --onefile --windowed --uac-admin --name ShadowCalc --add-data "chrome1.txt;." --add-data "wifi.txt;." calculatrice.py
```

## 6. Fonctionnement technique

1. **Leurre** : la calculatrice s'ouvre et reste utilisable ; la collecte tourne dans un
   thread séparé pour ne pas bloquer l'interface.
2. **Wi-Fi** : `netsh wlan show profiles` énumère les réseaux, puis
   `netsh wlan show profile name="<SSID>" key=clear` récupère la clé en clair.
3. **Cookies / mots de passe Chrome** :
   - la base `%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies` est
     **copiée** vers un fichier temporaire (le fichier est verrouillé par Chrome) ;
   - `Local State` fournit `encrypted_key`, encodée en base64 et préfixée `DPAPI` ;
   - cette clé maître (v20, 32 octets) est déchiffrée via **DPAPI**
     (`CryptUnprotectData`), qui exige le **profil utilisateur** et, hors session
     interactive, un **jeton SYSTEM** ;
   - chaque valeur de cookie est ensuite déchiffrée en **AES-256-GCM** (nonce de 12 octets,
     tag d'authentification en fin de blob, préfixe de version ignoré).
4. **App-Bound Encryption (ABE)** : sur les versions récentes de Chrome, la clé n'est plus
   protégée par le seul DPAPI mais liée à l'application via le service d'élévation, qui
   vérifie l'appelant. Contournement retenu : [décrire — ex. lancement de Chrome avec le
   drapeau de débogage, ou injection dans un processus de confiance].
5. **Historique** : lecture SQL de `History` (table `urls`), copiée au préalable.
6. **Rapport** : format `origine: URL / user: ... / pass: <hex>`.

## 7. Utilisation

```powershell
.\calculator.exe
```

Résultat écrit dans [`rapport.txt` / `%TEMP%`] et affiché en console.

## 8. Limites connues

- Chrome doit être **fermé ou redémarré** pour certaines versions d'ABE ;
- les profils autres que `Default` ne sont pas traités ;
- [Firefox / Edge non pris en charge] ;
- l'outil ne persiste pas : pas d'autorun, pas de C2, collecte unique au lancement.

## 9. Résultats attendus / démonstration

- scénario de démo : [compte de test, profil Wi-Fi de test, identifiants factices] ;
- preuve attendue : rapport contenant [N] identifiants et [M] profils Wi-Fi correctement
  déchiffrés, en moins de [X] secondes ;
  ![alt text](screenshot/image-1.png)
  ![alt text](screenshot/image.png)
  ![alt text](screenshot/image-2.png)


## 10 - Resourse 
github
sites web : 
    -https://fpt-is.com/en/insights/no-hacking-or-admin-rights-needed-how-voidstealer-steals-chrome/
    -https://www.techtudo.com.br/noticias/2018/0como-funciona-o-novo-gerenciador-de-senhas-do-chrome.ghtml
    -





