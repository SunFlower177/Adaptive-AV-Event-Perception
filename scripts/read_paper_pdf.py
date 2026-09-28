"""Extract and render locally cached papers using optional isolated PDF utilities."""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, required=True)
    parser.add_argument("--render-pages", type=int, nargs="*", default=[])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    pdf, output = args.pdf.resolve(), args.output.resolve()
    if not pdf.is_relative_to(ROOT) or not output.is_relative_to(ROOT / ".cache/literature"):
        raise ValueError("Read workspace papers and write only in .cache/literature")
    if len(set(args.render_pages)) != len(args.render_pages):
        raise ValueError("Duplicate page request")
    sys.path.insert(0, str(ROOT / ".tools/pdf-review"))
    from pypdf import PdfReader
    import pypdfium2 as pdfium
    import importlib.metadata as metadata
    reader = PdfReader(pdf)
    if any(n < 1 or n > len(reader.pages) for n in args.render_pages):
        raise ValueError("Page outside document")
    output.mkdir(parents=True, exist_ok=True)
    text = output / (pdf.stem + ".txt")
    text.write_text("\n".join(f"=== PDF PAGE {i} ===\n" + p.extract_text(extraction_mode="layout")
                              for i, p in enumerate(reader.pages, 1)), encoding="utf-8")
    generated = [text]
    with pdfium.PdfDocument(pdf) as document:
        for number in args.render_pages:
            page = document[number - 1]
            bitmap = page.render(scale=1.4)
            path = output / (pdf.stem + f"-page{number}.png")
            bitmap.to_pil().save(path)
            bitmap.close(); page.close()
            generated.append(path)
    info = {"source": pdf.relative_to(ROOT).as_posix(), "source_sha256": digest(pdf),
            "pages": len(reader.pages), "rendered_pages_1based": args.render_pages,
            "script_sha256": digest(Path(__file__)),
            "tools": {k: metadata.version(k) for k in ("pypdf", "pypdfium2", "Pillow")},
            "generated_sha256": {p.relative_to(ROOT).as_posix(): digest(p) for p in generated},
            "note": "Extraction/rendering only; visual inspection and scientific review are separate"}
    (output / (pdf.stem + "-read.json")).write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pages": len(reader.pages), "rendered": args.render_pages,
                      "source_sha256": info["source_sha256"]}))


if __name__ == "__main__":
    main()
