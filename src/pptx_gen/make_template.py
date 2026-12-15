import argparse
from pathlib import Path

from pptx import Presentation


def main() -> None:
    parser = argparse.ArgumentParser(description="Cree un template PowerPoint par défaut avec les layouts standards.")
    parser.add_argument("output", help="Chemin du fichier .pptx de template à créer")
    args = parser.parse_args()
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.save(args.output)


if __name__ == "__main__":
    main()
