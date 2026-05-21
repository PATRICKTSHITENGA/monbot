import random
import re
import unicodedata
from typing import Optional, Tuple


def normalize_text(text: str) -> str:
    """
    Normalise le texte pour faciliter la détection des mots-clés :
    - met en minuscules ;
    - enlève les accents ;
    - remplace les caractères spéciaux par des espaces.
    """
    if not text:
        return ""

    text = text.lower()
    text = unicodedata.normalize("NFD", text)
    text = "".join(char for char in text if unicodedata.category(char) != "Mn")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return text.strip()


KEYWORD_ALIASES = {
    "salutation": [
        "bonjour", "bonsoir", "salut", "bjr", "bsr", "hello", "slt",
        "coucou", "hi", "cc"
    ],

    "prix": [
        "prix", "tarif", "tarifs", "combien", "cout", "coute",
        "ca coute combien", "combien ca coute", "c est combien",
        "c'est combien", "montant", "facture", "devis", "prix svp",
        "combien pour", "ça coûte combien", "ça coute combien"
    ],

    "outils_ia_pro": [
        "ia", "intelligence artificielle", "outil ia", "outils ia",
        "ia pro", "outils ia pro", "chatgpt", "chatgpt pro",
        "gemini", "gemini pro", "assistant ia", "bot ia",
        "automatisation ia", "generer texte", "generer image",
        "prompt", "prompt ia", "ai", "openai", "google ia"
    ],

    "canva_pro": [
        "canva", "canva pro", "compte canva", "design canva",
        "canva premium", "canva professionnel", "canva equipe",
        "canva équipe"
    ],

    "site_web": [
        "site", "site web", "site internet", "creation site", "création site",
        "creer site", "créer site", "website", "page web", "boutique en ligne",
        "e commerce", "ecommerce", "portfolio", "blog", "landing page",
        "site vitrine", "site professionnel", "web"
    ],

    "design": [
        "design", "visuel", "visuels", "affiche", "affiches", "logo",
        "flyer", "flyers", "banniere", "bannière", "carte de visite",
        "cover", "couverture", "maquette", "poster", "publication",
        "post facebook", "post instagram", "story", "statut", "catalogue",
        "graphisme", "creation visuel", "création visuel"
    ],

    "invitation_electronique": [
        "invitation", "invitation electronique", "invitation électronique",
        "carte invitation", "faire part", "faire-part", "mariage",
        "anniversaire", "evenement", "événement", "ceremonie", "cérémonie",
        "invitation digitale", "invitation numerique", "invitation numérique"
    ],

    "automatisation": [
        "automatisation", "automatiser", "robot", "bot", "systeme automatique",
        "système automatique", "reponse automatique", "réponse automatique",
        "publication automatique", "workflow", "auto reponse", "auto réponse",
        "automatiser ma page", "automatiser mon business", "processus automatique"
    ],

    "campagne_facebook": [
        "campagne facebook", "publicite facebook", "publicité facebook",
        "facebook ads", "meta ads", "sponsorisation", "sponsoriser",
        "boostage", "booster", "boostage professionnel", "publicite",
        "publicité", "ads", "campagne publicitaire", "pub facebook",
        "booster publication", "booster ma page", "campagne professionnelle"
    ],

    "monetisation": [
        "monetisation", "monétisation", "monetiser", "monétiser",
        "monetisation facebook", "monétisation facebook",
        "monetisation tiktok", "monétisation tiktok",
        "monetisation youtube", "monétisation youtube",
        "gagner argent facebook", "gagner argent tiktok",
        "gagner argent youtube", "revenu facebook", "revenu youtube",
        "revenu tiktok", "creator", "creator studio", "etoiles facebook",
        "étoiles facebook"
    ],

    "creation_comptes": [
        "creation compte", "création compte", "creer compte", "créer compte",
        "compte facebook", "compte tiktok", "compte youtube",
        "page facebook", "chaine youtube", "chaîne youtube",
        "compte professionnel", "profil professionnel", "page professionnelle",
        "business manager", "meta business", "compte business",
        "compte pro", "creation page", "création page"
    ],

    "gestion_page": [
        "gestion page", "gerer ma page", "gérer ma page",
        "community manager", "community management", "gestion facebook",
        "gestion tiktok", "gestion youtube", "publier", "publication",
        "calendrier publication", "calendrier de publication",
        "contenu page", "contenu facebook", "administrer page"
    ],

    "installation_systeme": [
        "installation", "installer", "systeme", "système", "windows",
        "macbook", "mac", "formatage", "formater", "reinstaller",
        "réinstaller", "reinstallation", "réinstallation", "logiciel",
        "logiciels", "pilote", "pilotes", "driver", "drivers", "office",
        "microsoft office", "antivirus", "activation windows",
        "activation office", "installer windows", "installer mac",
        "installer logiciel"
    ],

    "maintenance": [
        "maintenance", "ordinateur", "pc", "laptop", "machine", "lent",
        "ordinateur lent", "probleme ordinateur", "problème ordinateur",
        "reparation", "réparation", "depannage", "dépannage", "bug",
        "panne", "virus", "nettoyage pc", "diagnostic", "diagnostiquer",
        "ma machine bug", "mon pc bug"
    ],

    "formation": [
        "formation", "apprendre", "cours", "initiation", "informatique",
        "excel", "word", "powerpoint", "bureautique", "reseaux",
        "réseaux", "programmation", "apprendre ia", "formation ia",
        "formation informatique", "cours informatique", "initiation informatique"
    ],

    "video_montage": [
        "montage video", "montage vidéo", "reels", "reel", "tiktok video",
        "video", "vidéo", "short", "youtube short", "clip", "montage",
        "monter video", "monter vidéo", "video promotionnelle",
        "vidéo promotionnelle"
    ],

    "whatsapp_business": [
        "whatsapp business", "whatsapp pro", "catalogue whatsapp",
        "bouton whatsapp", "lien whatsapp", "wa business",
        "business whatsapp", "whatsapp professionnel"
    ],

    "contact": [
        "contact", "whatsapp", "numero", "numéro", "telephone",
        "téléphone", "inbox", "adresse", "ou vous trouver",
        "où vous trouver", "vous etes ou", "vous êtes où",
        "localisation", "emplacement", "local", "bureau"
    ],

    "disponibilite": [
        "disponible", "vous faites", "vous pouvez", "possible",
        "service disponible", "vous avez", "vous proposez",
        "est ce possible", "c est possible", "c'est possible"
    ],
}


KEYWORD_RESPONSES = {
    "salutation": [
        "Bonjour 👋 Bienvenue chez Digital Smart. Nous sommes disponibles pour vous accompagner dans vos besoins informatiques et digitaux.",
        "Bonjour et bienvenue chez Digital Smart 🚀 Dites-nous le service dont vous avez besoin, nous allons vous orienter rapidement.",
        "Bonjour 👋 Merci de nous avoir contactés. Digital Smart vous accompagne en design, IA, sites web, automatisation, boostage, informatique et services digitaux."
    ],

    "prix": [
        "Bonjour 👋 Le tarif dépend du service demandé. Précisez s’il s’agit d’un site internet, d’un visuel, d’une automatisation, d’un outil IA, d’une installation système ou d’un boostage.",
        "Merci pour votre intérêt 🙏 Pour vous donner le bon prix, dites-nous exactement le service souhaité : design, site web, IA Pro, Canva Pro, monétisation, boostage, installation Windows/MacBook ou autre service informatique.",
        "Avec plaisir. Le prix varie selon le travail à faire. Expliquez-nous votre besoin et nous allons vous proposer une solution adaptée."
    ],

    "outils_ia_pro": [
        "Oui, Digital Smart vous accompagne avec les outils IA professionnels comme ChatGPT Pro, Gemini Pro et d’autres solutions IA 🤖 Dites-nous ce que vous voulez faire avec l’IA.",
        "Nous vous aidons à utiliser les outils IA Pro pour créer du contenu, automatiser certaines tâches, préparer des textes, améliorer votre communication et gagner du temps.",
        "Digital Smart propose un accompagnement en intelligence artificielle : prompts, assistants IA, automatisation, création de contenus, textes, visuels et organisation du travail."
    ],

    "canva_pro": [
        "Oui, nous accompagnons les clients avec Canva Pro pour créer des visuels professionnels : affiches, logos, invitations, publications, stories et supports de communication.",
        "Digital Smart peut vous aider avec Canva Pro pour rendre vos designs plus modernes et professionnels. Dites-nous le type de visuel que vous voulez créer.",
        "Avec Canva Pro, nous pouvons vous accompagner dans la création d’affiches, invitations électroniques, flyers, logos, publications Facebook et visuels business."
    ],

    "site_web": [
        "Oui, Digital Smart crée des sites internet professionnels 🚀 Dites-nous le type de site voulu : site vitrine, boutique en ligne, portfolio, blog ou site pour entreprise.",
        "Nous pouvons créer votre site internet professionnel. Précisez votre activité, les pages souhaitées et si vous voulez un site simple ou une boutique en ligne.",
        "Digital Smart vous accompagne dans la création de sites modernes, propres et adaptés à votre activité. Expliquez-nous votre projet."
    ],

    "design": [
        "Oui, nous réalisons des designs professionnels : affiches, logos, flyers, invitations électroniques, visuels Facebook, couvertures, cartes de visite et supports de communication.",
        "Digital Smart peut vous aider avec un visuel propre et professionnel. Envoyez-nous le texte, le logo, les couleurs souhaitées et l’objectif du design.",
        "Nous faisons des affiches, flyers, logos, publications Facebook, stories, bannières et invitations électroniques avec un rendu professionnel."
    ],

    "invitation_electronique": [
        "Oui, nous créons des invitations électroniques professionnelles pour mariages, anniversaires, cérémonies et événements. Envoyez-nous le texte, la date, le lieu et le style souhaité.",
        "Digital Smart réalise des cartes d’invitation électroniques modernes et élégantes. Dites-nous l’événement, les couleurs souhaitées et les informations à mettre.",
        "Nous pouvons vous faire une invitation électronique propre et professionnelle. Envoyez les noms, la date, le lieu, l’heure et le thème de l’événement."
    ],

    "automatisation": [
        "Oui, nous pouvons vous aider à automatiser certaines tâches : réponses automatiques, publications, gestion de contenus, formulaires, notifications et organisation de travail.",
        "Digital Smart propose des solutions d’automatisation simples et professionnelles. Dites-nous ce que vous voulez automatiser exactement.",
        "Nous pouvons créer des systèmes simples pour automatiser vos réponses, vos publications, votre gestion de clients ou certaines tâches répétitives."
    ],

    "campagne_facebook": [
        "Oui, nous faisons des campagnes Facebook professionnelles et du boostage publicitaire bien organisé. Dites-nous votre objectif : visibilité, messages, ventes, abonnés ou trafic.",
        "Digital Smart peut vous accompagner pour sponsoriser vos publications de manière professionnelle. Envoyez-nous la publication, le budget, la durée et la cible souhaitée.",
        "Nous gérons les campagnes Facebook Ads et le boostage professionnel. Les résultats dépendent du budget, du ciblage, du contenu et de la durée de la campagne."
    ],

    "monetisation": [
        "Oui, nous pouvons vous orienter sur la monétisation Facebook, TikTok et YouTube. L’acceptation dépend toujours des conditions de chaque plateforme. Dites-nous la plateforme concernée.",
        "Digital Smart accompagne les créateurs dans la préparation de leurs comptes pour la monétisation Facebook, TikTok ou YouTube. Envoyez-nous votre lien de page ou chaîne pour une première analyse.",
        "Nous pouvons analyser votre page, compte TikTok ou chaîne YouTube et vous dire ce qu’il faut améliorer pour avancer vers la monétisation. Aucun résultat n’est garanti, car chaque plateforme a ses règles."
    ],

    "creation_comptes": [
        "Oui, nous créons et configurons des comptes professionnels Facebook, TikTok et YouTube : photo, bio, description, paramètres, identité visuelle et optimisation de base.",
        "Digital Smart peut vous aider à créer une page Facebook professionnelle, un compte TikTok professionnel ou une chaîne YouTube bien présentée. Dites-nous la plateforme souhaitée.",
        "Nous pouvons configurer vos comptes professionnels pour donner une image sérieuse à votre activité : Facebook, TikTok, YouTube, WhatsApp Business et autres plateformes."
    ],

    "gestion_page": [
        "Oui, Digital Smart peut vous accompagner dans la gestion professionnelle de votre page : publications, visuels, calendrier de contenu, optimisation et stratégie digitale.",
        "Nous aidons les pages Facebook, TikTok et YouTube à avoir une meilleure présentation, des contenus réguliers et une communication plus professionnelle.",
        "Pour gérer votre page, nous pouvons vous proposer une organisation de contenus, des visuels, des textes, des campagnes sponsorisées et un suivi professionnel."
    ],

    "installation_systeme": [
        "Oui, nous faisons l’installation et la configuration de systèmes sur Windows et MacBook 💻 Précisez le modèle de votre machine et le problème rencontré.",
        "Nous pouvons vous aider pour l’installation système, logiciels, pilotes, Office, antivirus et configuration de base. Dites-nous si c’est Windows ou MacBook.",
        "Digital Smart intervient pour installation Windows, configuration MacBook, logiciels, pilotes, Office, antivirus et optimisation de machine."
    ],

    "maintenance": [
        "Oui, nous faisons aussi l’assistance et le dépannage informatique. Expliquez-nous le problème de votre ordinateur : lenteur, panne, logiciel, système ou connexion.",
        "Digital Smart peut vous accompagner pour la maintenance informatique. Dites-nous le modèle de la machine et le problème exact.",
        "Nous pouvons diagnostiquer les problèmes de votre PC ou MacBook : lenteur, virus, bugs, système, logiciels, pilotes ou panne."
    ],

    "formation": [
        "Oui, nous proposons aussi un accompagnement en informatique selon le besoin : bureautique, outils IA, réseaux, programmation de base ou gestion digitale.",
        "Nous pouvons vous orienter pour une formation ou une initiation. Précisez le domaine que vous voulez apprendre.",
        "Digital Smart accompagne les débutants en informatique, bureautique, outils IA, création de contenus, gestion de page et bases de la programmation."
    ],

    "video_montage": [
        "Oui, nous pouvons vous accompagner dans le montage de vidéos courtes pour Facebook, TikTok, Reels, Shorts et contenus promotionnels.",
        "Digital Smart peut vous aider à préparer des vidéos professionnelles pour vos pages. Dites-nous le type de vidéo et l’objectif du contenu.",
        "Nous faisons aussi des montages simples et professionnels pour Reels, TikTok, YouTube Shorts, annonces et publications digitales."
    ],

    "whatsapp_business": [
        "Oui, nous pouvons vous aider à configurer WhatsApp Business : profil professionnel, catalogue, message d’accueil, réponses rapides et lien WhatsApp.",
        "Digital Smart configure WhatsApp Business pour donner une image plus professionnelle à votre activité. Dites-nous le type de business.",
        "Nous pouvons vous aider à ajouter un bouton WhatsApp, créer un lien WhatsApp et organiser votre catalogue de produits ou services."
    ],

    "contact": [
        "Vous pouvez nous écrire directement en inbox pour une prise en charge rapide. Précisez votre besoin et nous allons vous répondre.",
        "Merci de nous contacter 👋 Envoyez-nous les détails du service souhaité et votre disponibilité pour être orienté rapidement.",
        "Écrivez-nous en message privé avec votre besoin exact : design, site internet, IA Pro, boostage, monétisation, installation système ou autre service digital."
    ],

    "disponibilite": [
        "Oui, ce service peut être étudié selon votre besoin. Donnez-nous plus de détails pour vous proposer la meilleure solution.",
        "C’est possible. Expliquez-nous exactement ce que vous voulez faire et nous allons vous orienter.",
        "Oui, Digital Smart propose plusieurs services informatiques et digitaux. Dites-nous ce dont vous avez besoin exactement."
    ],
}


def detect_keyword(message: str) -> Optional[str]:
    """
    Détecte le type de service demandé dans un commentaire Facebook.
    Retourne le nom de la catégorie ou None si aucun mot-clé n’est trouvé.
    """
    normalized = normalize_text(message)
    words = set(normalized.split())

    for keyword, aliases in KEYWORD_ALIASES.items():
        for alias in aliases:
            normalized_alias = normalize_text(alias)

            # Pour les très petits mots comme "ia", on évite les faux positifs.
            if len(normalized_alias) <= 2:
                if normalized_alias in words:
                    return keyword
            else:
                if normalized_alias in normalized:
                    return keyword

    return None


def build_reply(message: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Retourne :
    - keyword : la catégorie détectée ;
    - reply : la réponse automatique correspondante.

    Si aucun mot-clé n’est trouvé, retourne (None, None).
    """
    keyword = detect_keyword(message)

    if keyword is None:
        return None, None

    return keyword, random.choice(KEYWORD_RESPONSES[keyword])
