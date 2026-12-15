# pptx-generator

Génère une présentation PowerPoint à partir d'un prompt utilisateur, du template `template_fr.pptx` et de documents de contexte, via un LLM Azure (100 % interne).

## Fonctionnement

1. Les documents fournis (PDF, DOCX, PPTX, XLSX, TXT, MD) sont convertis en texte pour le contexte du LLM ; les images des PDF sont extraites dans `--images-dir`.
2. Le LLM Azure reçoit le prompt + le contexte et renvoie un **JSON structuré** : slides de type `title`, `agenda`, `section`, `content`, `table`, `diagram`, `image`.
3. Le JSON est appliqué sur les layouts nommés du template (`TPL_LAYOUT_FIRST_PAGE`, `TPL_LAYOUT_TOC`, `TPL_LAYOUT_SECTION`, `TPL_LAYOUT_CONTENT`, `TPL_LAYOUT_CONTENT_WITH_TABLE`, `TPL_LAYOUT_CONTENT_WITH_IMAGE`) en remplissant les placeholders `TPL_*`. Les tableaux et diagrammes sont des objets PowerPoint **natifs** (aucune image générée par le LLM).

## Installation (avec uv, recommandé)

```bash
uv sync --extra dev
```

Alternative avec pip :

```bash
pip install -e ".[dev]"
```

## Configuration (Azure OpenAI)

Créez un fichier `.env` à la racine du projet (chargé automatiquement, espaces et guillemets acceptés) :

```dotenv
AZURE_OPENAI_ENDPOINT = "https://<votre-resource>.openai.azure.com"
AZURE_OPENAI_API_KEY = "<cle>"
AZURE_OPENAI_DEPLOYMENT = "<nom-du-deploiement>"
```

Ou variables d'environnement classiques :

```bash
export AZURE_OPENAI_ENDPOINT="https://<votre-resource>.openai.azure.com"
export AZURE_OPENAI_API_KEY="<cle>"
export AZURE_OPENAI_DEPLOYMENT="<nom-du-deploiement>"
```

`.env` est dans le `.gitignore` : ne commitez jamais vos clés.

## Utilisation

```bash
uv run pptx-gen --prompt "Présentation sur la transition énergétique" \
         --documents rapport.pdf notes.docx data.xlsx \
         --template template_fr.pptx \
         --output sortie.pptx
```

(ou `pptx-gen ...` directement si l'environnement virtuel est activé)

## Tests

```bash
uv run pytest
```
