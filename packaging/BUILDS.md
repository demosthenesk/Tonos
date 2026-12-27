# Από πού βγήκε κάθε αρχείο της 1.1.0

Και τα πέντε χτίστηκαν από αυτόν τον κώδικα, σε Linux.

| Αρχείο | Script | Κύριες βιβλιοθήκες |
|---|---|---|
| `Tonos-1.1.0-win-x64-portable.zip` | `build_windows_wine.sh` | Python 3.8.10, PySide2 5.15.2.1 |
| `Tonos-1.1.0-win-x86-portable.zip` | `build_windows_wine.sh x86` | Python 3.8.10, PySide2 5.15.2.1 |
| `Tonos-1.1.0-winxp-x86-portable.zip` | `build_windows_xp.sh` | Python 3.4.4, PySide 1.2.4 (Qt 4.8.7) |
| `Tonos-1.1.0-linux-x86_64.AppImage` | `build_appimage.sh` | Python 3.12, PySide6 6.8.1 |
| `Tonos-1.1.0-android.apk` | `build_apk.sh` | JDK 21, Gradle 9.9.4, Android Gradle plugin 9.5.3, build tools 37.0.0 |

Ένα νέο χτίσιμο έχει το ίδιο περιεχόμενο, αλλά όχι το ίδιο SHA-256, γιατί αλλάζουν οι ώρες των αρχείων.
