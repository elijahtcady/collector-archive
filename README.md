# Elijah T. Cady · Collector Archive

A static trading card journal and digital collection catalog. The main pages and journal articles are editable Markdown. Catalog entries are editable spreadsheet rows.

## Editing the collection

Open `content/cards.csv` in a spreadsheet or UTF-8 text editor. Import the **card_number** column as text to preserve leading zeroes and fractions such as `1/115`. Enter one confirmed card per row, in desired display order. Keep the header row, leave unknown details blank, and export as **CSV UTF-8**. Spreadsheet software quotes text containing commas or line breaks.

| Column | Content |
| --- | --- |
| card_name | Printed card name, required for each populated row. |
| set, release_year, card_number | Set title, printing year, and printed collector number. |
| variant | Language, edition, stamp, finish, or other distinguishing printing details. |
| grading_company, grade, subgrades | Exact grader, label grade, and any issued subgrades. Leave blank for a raw card or pending submission. |
| population, population_as_of, population_source | Company, grade tier and count, ISO date (YYYY-MM-DD), and HTTPS report link. Complete all three columns or leave them blank. |
| photographs, photo_alt_text | Filenames and matching descriptions, with a vertical bar between multiple photos. |
| collector_notes | Public observations about artwork, condition, printing, or documented provenance. |

### Adding photographs

Place original or authorized images under `assets/cards/`. Supported extensions are WebP, JPEG, PNG and AVIF. Export at a web-friendly resolution, remove location and device metadata, and check for background or reflection details before adding images. Keep third-party permissions and include required credits in the notes.

In the **photographs** cell, enter filenames relative to that folder, such as `front.webp|reverse.webp`. In **photo_alt_text**, describe the same images in order, such as `Front with set stamp beside the illustration|Reverse showing the printed border`. A row can have zero or more images. The build identifies missing files or unmatched descriptions with the CSV line number.

### Editing the journal

Add a file called `content/articles/descriptive-title.md`. Place the title on the first line as a Markdown level-one heading, followed by a blank line, an opening paragraph, and sections using level-two headings. Add sources with `[Publisher or report title](https://...)`. Keep the filename stable when revising the article to retain its URL. Cite the observation date and scope for population figures and market records. Identify editorial conclusions and estimates where they appear.

Edit the corresponding Markdown files under `content/` when updating the Pokémon, Magic, grading and Ampharos reference pages. Rebuild the site and inspect the relevant pages after changes.

## Preview and release

Requires Python 3.9 or newer and Pandoc. Run `python3 build.py` from the project directory and open `dist/index.html`. The preview build includes noindex on every page. Relative navigation also works from a GitHub Pages project subdirectory. The supplied offline review file has the same pages in a single document.

The Pages workflow runs **only on manual dispatch**. After editorial approval, create or select the separate `collector-archive` repository, choose GitHub Actions under Settings → Pages, and manually run “Publish approved collector archive”. On GitHub Free, Pages hosting requires a public source repository. Confirm source visibility before launch. The workflow uses the actual Pages URL for production canonicals, the sitemap and Open Graph URLs. Enable Enforce HTTPS in Pages settings and verify the live URL after deployment.

## Contact and discovery

Set `public_contact_url` in `site.json` to an approved HTTPS collector-inquiry destination. An externally hosted form can receive messages without exposing the recipient address. With the field empty, visitors can save a local inquiry draft. Set `professional_url` only after verifying the live personal professional site. The build adds the link on the biography page.

Google Search Console and Bing Webmaster Tools support URL-prefix verification. Enter the provider's verification token in `google_verification` or `bing_verification` and rebuild. Once the site is live, verify ownership in each console and submit the deployed sitemap.xml. A GitHub Pages project shares its origin with the user site. Crawlers read robots.txt at the origin root; per-page robots meta tags control indexing for the project preview.

## Domain options

Use the free GitHub Pages URL for launch. If a dedicated domain is desired, **elijahcadycards.com** identifies the collector and subject, **elicadycards.com** uses the shorter familiar name, and **cadycardarchive.com** matches the publication. Availability and renewal pricing require a live registry and registrar check. Verify the chosen domain in GitHub before attaching it. Sources: [ICANN lookup](https://lookup.icann.org/), [GitHub custom domains](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/about-custom-domains-and-github-pages), [GitHub HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https).

## Artwork and ownership

The four editorial images are original AI-generated illustrations of fictional card designs. They serve as visual introductions. The personal showcase is populated only by the spreadsheet of confirmed holdings. The Ampharos article documents publicly cataloged examples and credits the original sales and grading records.
