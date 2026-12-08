"""Build expandable collection records from an editable CSV."""
import csv
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parent
HEADERS = (
    "card_name", "set", "release_year", "card_number", "variant", "grading_company",
    "grade", "subgrades", "population", "population_as_of", "population_source",
    "photographs", "photo_alt_text", "collector_notes",
)
LABELS = {
    "set": "Set", "release_year": "Release year", "card_number": "Card number",
    "variant": "Variant", "grading_company": "Grading company", "grade": "Grade",
    "subgrades": "Subgrades",
}
STYLES = """<style>
.catalog {margin:2rem 0 3rem}
.catalog details,.catalog-intro {background:#191917;border:1px solid #464033;border-radius:5px}
.catalog details + details {margin-top:.85rem}
.catalog summary {display:flex;align-items:center;gap:1rem;cursor:pointer;padding:1.15rem;list-style:none}
.catalog summary::-webkit-details-marker {display:none}
.catalog summary::after {content:'+';margin-left:auto;color:#d6be86;font:1.65rem Georgia,serif}
.catalog details[open] summary::after {content:'−'}
.catalog summary:focus-visible,.catalog a:focus-visible {outline:2px solid #ddc788;outline-offset:2px}
.catalog-thumb {width:3.2rem;height:4rem;object-fit:contain}
.catalog summary strong {display:block;color:#f5efe5;font:1.5rem/1.2 Georgia,serif}
.catalog summary small,.catalog dt {color:#cbbfa8;font-size:.89rem;line-height:1.8}
.catalog-record {padding:1.2rem;border-top:1px solid #464033}
.catalog dl {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,11rem),1fr));gap:1rem;margin:1rem 0}
.catalog dd {margin:0;color:#eee9df;overflow-wrap:anywhere}
.catalog-photos {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,14rem),1fr));gap:1rem}
.catalog-photos img {width:100%;max-height:26rem;object-fit:contain;background:#10110f}
.catalog-intro {max-width:58rem;padding:clamp(1.35rem,4vw,3.25rem);border-left:3px solid #b09a69}
.catalog-intro h2 {margin:0 0 .7rem}.catalog-intro p {max-width:58ch}
.catalog a {color:#ead19a;text-underline-offset:.23em}
</style>"""


def photos(row):
    filenames = row["photographs"].split("|") if row["photographs"] else []
    descriptions = row["photo_alt_text"].split("|") if row["photo_alt_text"] else []
    if len(filenames) != len(descriptions):
        raise ValueError("Each photograph requires matching alt text.")
    images = []
    directory = (ROOT / "assets/cards").resolve()
    for filename, description in zip(filenames, descriptions):
        path = Path(filename.strip())
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".avif"}:
            raise ValueError("Use a relative image filename under assets/cards/.")
        full_path = (directory / path).resolve()
        if not full_path.is_relative_to(directory) or not full_path.is_file():
            raise ValueError(f"Photograph missing from assets/cards/: {path}")
        if not description.strip():
            raise ValueError("Supply descriptive alt text for every photograph.")
        images.append(("assets/cards/" + quote(path.as_posix()), escape(description.strip())))
    return images


def entry(row):
    if not row["card_name"]:
        raise ValueError("Enter a card name.")
    images = photos(row)
    summary = " · ".join(escape(row[field]) for field in ("set", "release_year", "variant") if row[field])
    thumb = f'<img class="catalog-thumb" src="{images[0][0]}" alt="" loading="lazy">' if images else ""
    facts = [f"<div><dt>{label}</dt><dd>{escape(row[key])}</dd></div>" for key, label in LABELS.items() if row[key]]
    if any(row[field] for field in ("population", "population_as_of", "population_source")):
        source = urlsplit(row["population_source"])
        if not row["population"] or source.scheme != "https" or not source.netloc:
            raise ValueError("A population observation requires a count, date and HTTPS source URL.")
        observed = date.fromisoformat(row["population_as_of"]).isoformat()
        url = escape(row["population_source"])
        facts.append(f'<div><dt>Population</dt><dd>{escape(row["population"])} · <a href="{url}">Report, {observed}</a></dd></div>')
    figures = "".join(f'<a href="{url}" aria-label="Open full photograph: {desc}"><img src="{url}" alt="{desc}" loading="lazy" decoding="async"></a>' for url, desc in images)
    notes = escape(row["collector_notes"]).replace("\n", "<br>")
    return "".join((
        '<details><summary>', thumb, '<span><strong>', escape(row["card_name"]),
        '</strong><small>', summary, '</small></span></summary><div class="catalog-record">',
        f'<div class="catalog-photos">{figures}</div>' if figures else "",
        f'<dl>{"".join(facts)}</dl>' if facts else "",
        f"<h3>Collector notes</h3><p>{notes}</p>" if notes else "", "</div></details>",
    ))


def gallery_html():
    entries = []
    with (ROOT / "content/cards.csv").open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or set(reader.fieldnames) != set(HEADERS) or len(reader.fieldnames) != len(HEADERS):
            raise ValueError("Keep the original column names in content/cards.csv.")
        for row in reader:
            if None in row:
                raise ValueError(f"Extra columns in content/cards.csv at line {reader.line_num}.")
            row = {key: (value or "").strip() for key, value in row.items()}
            if any(row.values()):
                try:
                    entries.append(entry(row))
                except ValueError as exc:
                    raise ValueError(f"content/cards.csv, line {reader.line_num}: {exc}") from exc
    if not entries:
        entries.append('<section class="catalog-intro"><h2>Inside the catalog</h2><p>Individual collection entries will appear here as photographs and card details are added. For a closer look at what a set stamp can tell us, explore the reference study of Ampharos from EX Unseen Forces.</p><a href="ampharos.html">Read the Ampharos study</a></section>')
    return STYLES + '<div class="catalog">' + "".join(entries) + "</div>"
