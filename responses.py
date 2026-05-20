import random
from typing import Optional, Tuple


KEYWORD_RESPONSES = {
    "bonjour": [
        "Bonjour, merci pour votre message. Comment pouvons-nous vous aider aujourd'hui ?",
        "Bonjour et bienvenue. Nous sommes disponibles pour vous renseigner.",
    ],
    "prix": [
        "Merci pour votre intérêt. Pouvez-vous nous préciser le produit ou service concerné afin que nous vous donnions le bon prix ?",
        "Avec plaisir. Dites-nous le modèle ou l'offre qui vous intéresse, et nous vous répondons avec le tarif exact.",
    ],
    "livraison": [
        "Oui, la livraison est possible selon votre zone. Pouvez-vous nous indiquer votre ville ou commune ?",
        "Nous pouvons vous renseigner sur la livraison. Merci de préciser votre adresse ou votre zone.",
    ],
}


def detect_keyword(message: str) -> Optional[str]:
    normalized = message.lower()
    for keyword in KEYWORD_RESPONSES:
        if keyword in normalized:
            return keyword
    return None


def build_reply(message: str) -> Tuple[Optional[str], Optional[str]]:
    keyword = detect_keyword(message)
    if keyword is None:
        return None, None
    return keyword, random.choice(KEYWORD_RESPONSES[keyword])
