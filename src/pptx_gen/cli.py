import argparse
from pathlib import Path

from .builder import build_presentation
from .config import load_azure_config
from .content import parse_deck
from .documents import extract_images, extract_text, supported
from .llm import generate_deck_json


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="pptx-gen",
        description="Genere une presentation PowerPoint a partir d'un prompt et de documents de contexte.",
    )
    parser.add_argument("--prompt", required=True, help="Prompt de l'utilisateur")
    parser.add_argument("--documents", nargs="*", default=[], help="Fichiers de contexte (PDF, DOCX, PPTX, XLSX, TXT, MD)")
    parser.add_argument("--template", default="template_fr.pptx", help="Chemin du template PowerPoint")
    parser.add_argument("--output", default="presentation.pptx", help="Fichier .pptx de sortie")
    parser.add_argument("--images-dir", default="extracted_images", help="Dossier pour les images extraites des documents")
    args = parser.parse_args()

    documents = []
    images = []
    for doc in args.documents:
        if not supported(doc):
            raise SystemExit(f"Format non supporte: {doc}")
        documents.append((Path(doc).name, extract_text(doc)))
        images.extend(extract_images(doc, args.images_dir))

    config = load_azure_config()
    deck_json = generate_deck_json(config, args.prompt, documents, images)
    deck = parse_deck(deck_json)
    prs = build_presentation(args.template, deck, image_dir=args.images_dir)
    prs.save(args.output)
    print(f"Presentation generee: {args.output} ({len(deck.slides)} slides)")


if __name__ == "__main__":
    main()
