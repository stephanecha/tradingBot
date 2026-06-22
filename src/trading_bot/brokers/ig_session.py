import json
import re
import time

RETRYABLE_ERRORS = (
    "service.security.internal.system.failure",
    "error.public-api.failure",
)


def connect_ig_service(service, account_number: str | None, session_version: str = "3") -> str:
    """
    Ouvre une session IG avec retry et repli v2 si v3 echoue.
    Retourne la version de session utilisee.
    """
    if session_version == "3" and not account_number:
        raise RuntimeError(
            "IG_ACCOUNT_NUMBER est requis pour une session v3. "
            "Ajoutez votre numero de compte CFD demo dans .env (ex: Z6CAO0)."
        )

    versions = [session_version]
    if session_version == "3":
        versions.append("2")

    errors: list[str] = []
    for version in versions:
        for attempt in range(3):
            try:
                if version == "3":
                    service.create_session(version="3")
                else:
                    service.create_session()
                return version
            except Exception as exc:
                code = _extract_ig_error(str(exc))
                errors.append(f"v{version} essai {attempt + 1}: {code}")
                if _is_retryable(code) and attempt < 2:
                    time.sleep(2**attempt)
                    continue
                break

    raise RuntimeError(format_ig_auth_error(errors, account_number))


def format_ig_auth_error(errors: list[str] | str, account_number: str | None = None) -> str:
    if isinstance(errors, str):
        details = _extract_ig_error(errors)
        error_lines = [details]
    else:
        details = errors[-1].split(": ", 1)[-1] if errors else "inconnue"
        error_lines = errors

    lines = [
        "Connexion IG impossible.",
        f"Derniere erreur : {details}",
        "",
        "Tentatives :",
        *[f"  - {line}" for line in error_lines],
        "",
        "Verifications :",
        "1. IG_USERNAME = identifiant API demo (section 'Identifiants demo pour votre API')",
        "2. IG_PASSWORD = mot de passe de cette section (pas le mot de passe ig.com)",
        "3. IG_API_KEY = la longue chaine generee (pas le nom 'RobotDemo')",
        "4. IG_ACCOUNT_TYPE=DEMO",
        f"5. IG_ACCOUNT_NUMBER={'OK' if account_number else 'MANQUANT'} (ex: Z6CAO0)",
        "6. Attendre 2-5 min apres creation/modification de la cle API",
    ]

    if "invalid-details" in details.lower():
        lines.append("-> Identifiants incorrects (username, password ou API key).")
    if "internal.system.failure" in details.lower():
        lines.extend(
            [
                "-> Erreur interne IG (souvent temporaire sur le compte demo).",
                "-> Reessayez dans quelques minutes ou testez IG_SESSION_VERSION=2 dans .env",
                "-> Verifiez le statut : https://status.ig.com/",
            ]
        )
    if not account_number:
        lines.append("-> Definissez IG_ACCOUNT_NUMBER avec le numero CFD affiche dans IG.")

    return "\n".join(lines)


def _is_retryable(code: str) -> bool:
    return any(marker in code for marker in RETRYABLE_ERRORS)


def _extract_ig_error(message: str) -> str:
    if message.startswith("v") and ": " in message:
        message = message.split(": ", 1)[-1]

    match = re.search(r"\{.*\}", message, re.DOTALL)
    if not match:
        return message.strip()
    try:
        payload = json.loads(match.group())
        return payload.get("errorCode", message)
    except json.JSONDecodeError:
        return message.strip()
