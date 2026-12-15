import json
import os

from .config import AzureConfig

SYSTEM_PROMPT = """Tu es un assistant qui conçoit des présentations PowerPoint.
Tu réponds UNIQUEMENT avec un objet JSON valide, sans texte autour, qui respecte ce schéma :

{
  "title": "titre de la présentation",
  "slides": [
    {"kind": "title",   "title": "...", "subtitle": "...", "bullets": ["date", "intervenant"]},
    {"kind": "agenda",  "title": "Sommaire", "bullets": ["liste des sections"]},
    {"kind": "section", "title": "titre de la section", "number": "01", "bullets": ["sous-titre éventuel"]},
    {"kind": "content", "title": "...", "bullets": ["point 1", "point 2"]},
    {"kind": "table",   "title": "...", "caption": "...", "table": {"headers": ["col1", "col2"], "rows": [["a", "b"]]}},
    {"kind": "diagram", "title": "...", "diagram": {"nodes": [{"id": "n1", "label": "...", "shape": "rounded|rect|ellipse|diamond"}], "edges": [{"source": "n1", "target": "n2", "label": "..."}]}},
    {"kind": "image",   "title": "...", "image": "nom-du-fichier-image.ext", "caption": "légende", "bullets": ["point 1"]}
  ]
}

Règles :
- Rédige tout le contenu dans la même langue que le prompt de l'utilisateur.
- Toujours commencer par une slide "title", puis une slide "agenda".
- Utiliser "section" pour introduire chaque grande partie, avec "number" (ex: "01").
- Préférer "content" pour le texte, "table" pour des données chiffrées, "diagram" pour des processus/flux/organigrammes.
- Pour "image", utiliser UNIQUEMENT un nom de fichier présent dans la liste des images extraites fournie par l'utilisateur ; ne jamais inventer d'image.
- Ne génère aucune image toi-même : uniquement du texte et des descriptions structurées.
"""


def build_user_prompt(prompt: str, documents: list[tuple[str, str]], images: list[str]) -> str:
    parts = [f"Prompt de l'utilisateur :\n{prompt}", ""]
    if documents:
        parts.append("Documents de contexte :")
        for name, text in documents:
            parts.append(f"--- {name} ---\n{text}\n")
    if images:
        parts.append("Images extraites des documents (noms de fichiers disponibles pour les slides 'image') :")
        parts.extend(f"- {os.path.basename(img)}" for img in images)
    else:
        parts.append("Aucune image extraite des documents.")
    return "\n".join(parts)


def generate_deck_json(config: AzureConfig, prompt: str, documents: list[tuple[str, str]], images: list[str]) -> str:
    from openai import AzureOpenAI

    client = AzureOpenAI(
        azure_endpoint=config.endpoint,
        api_key=config.api_key,
        api_version=config.api_version,
    )
    user_prompt = build_user_prompt(prompt, documents, images)
    try:
        response = client.chat.completions.create(
            model=config.deployment,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
            temperature=0.4,
        )
    except Exception as exc:
        raise SystemExit(
            f"Connexion au LLM Azure impossible.\n"
            f"Endpoint utilise : {config.endpoint}\n"
            f"Deploiement : {config.deployment}\n"
            f"Verifiez AZURE_OPENAI_ENDPOINT dans votre .env (pas de '<...>' ou d'espace parasite), "
            f"et si vous passez par un proxy entreprise, que le domaine *.openai.azure.com est autorise "
            f"(variables HTTP_PROXY/HTTPS_PROXY, ou NO_PROXY).\n"
            f"Erreur d'origine : {type(exc).__name__}: {exc}"
        ) from exc
    content = response.choices[0].message.content
    json.loads(content)
    return content
