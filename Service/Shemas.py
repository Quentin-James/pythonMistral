import os
import sys
from dotenv import load_dotenv
from mistralai import Mistral

from Service.response import to_plain_text


def extract_text_from_res(res):
    # tente d'extraire le texte depuis les réponses SDK/dict
    if res is None:
        return None
    if isinstance(res, str):
        return res
    if isinstance(res, dict):
        for key in ("choices", "outputs", "result"):
            seq = res.get(key)
            if isinstance(seq, list) and seq:
                first = seq[0]
                if isinstance(first, dict):
                    # différents emplacements possibles
                    for candidate in (
                        (first.get("message") or {}).get("content"),
                        first.get("content"),
                        first.get("text"),
                        first.get("output"),
                        first.get("response"),
                    ):
                        if candidate:
                            return candidate
        return res.get("text") or res.get("content") or str(res)
    try:
        return str(res)
    except Exception:
        return None



def generate_schema(prompt: str = "make a shema of a python application structure", model: str = "mistral-medium"):
    """Génère un schema via l'API Mistral et retourne le texte de la réponse (texte complet)."""
    load_dotenv()
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key:
        raise RuntimeError("MISTRAL_API_KEY non définie. Configurez .env ou la variable d'environnement.")

    with Mistral(api_key=api_key) as mistral:
        res = mistral.chat.complete(
            model=model,
            messages=[{"content": prompt, "role": "user"}],
            stream=False,
        )

    # L'objet SDK a une structure : res.choices[0].message.content
    # Essayons d'abord d'accéder directement à l'attribut
    try:
        if hasattr(res, 'choices') and res.choices:
            first_choice = res.choices[0]
            if hasattr(first_choice, 'message') and hasattr(first_choice.message, 'content'):
                text = first_choice.message.content
                if text:
                    return text.replace("\r\n", "\n")
    except Exception:
        pass

    # Fallback: utiliser to_plain_text qui gère aussi les chaînes SDK
    text = to_plain_text(res)
    if text:
        return text.replace("\r\n", "\n")
    return None


def main():
    # Charge les variables du fichier .env si présent
    load_dotenv()

    api_key = os.getenv("MISTRAL_API_KEY")
    try:
        with Mistral(api_key=api_key) as mistral:
            res = mistral.chat.complete(
                model="mistral-medium",
                messages=[
                    {
                        "content": "make a shema of a python application structure",
                        "type":"json_shema",
                        "role": "user",
                        ##toolchoice auto
                        "toolchoise":"auto"
                    },
                ],
                stream=False,
            )

        # Affiche la réponse brute
        print("Réponse brute:", res)

    except Exception as e:
        # Erreurs réseau / API — afficher des infos utiles sans divulguer la clé
        print("Erreur lors de l'appel à l'API Mistral:", type(e).__name__, str(e))
        # Si l'exception a des attributs HTTP (SDKError), essayons d'en extraire plus d'infos
        try:
            http_res = getattr(e, 'http_res', None)
            http_res_text = getattr(e, 'http_res_text', None)
            if http_res is not None or http_res_text is not None:
                print("Détails HTTP:")
                if http_res is not None:
                    print(http_res)
                if http_res_text is not None:
                    print(http_res_text)
        except Exception:
            pass
        # Quitter avec code erreur
        sys.exit(1)


if __name__ == "__main__":
    main()
