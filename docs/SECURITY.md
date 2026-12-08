# Security notes

## HSE officer account (admin)
- One officer account per app install, or per Claude artifact. It holds the name, designation, optional employee ID, optional photo and password. The account and photo are not in backup files.
- The password is hashed with **PBKDF2-SHA-256 (150,000 rounds) and a random salt**. Only the hash is stored.
- A **recovery code** (12 characters) is shown once when the account is created. It is also stored only as a hash. Using it forces a new password and issues a new code.
- The officer is signed out after **15 minutes without activity**, or when they tap the lock icon.
- **Protected actions:** add, edit or delete crew; PPE issue; project details; clearing checks; removing site photos; backup export and import.
- **Open actions:** daily checks, site conditions, PDFs and the text summary, so supervisors can work without the officer.

## What the password does not do
It is an in-app lock, not encryption. Someone with full access to an unlocked phone and developer tools could still read the stored records. Protect the device itself with a screen lock, and store PDFs and backups safely. Backups contain personal data and photos.

## Forgotten password
Use the recovery code. If that is lost too:
- **Installed or web app:** export isn't possible without the officer. Clearing the app's data (or uninstalling) removes the account *and all records*. Keep regular backups.
- **Claude web version:** ask Claude to remove the HSE officer account from your artifact's storage. Your records stay.

## Data in transit
The installed app makes no network requests for your data. The only network use is loading app files, before they are cached offline.
