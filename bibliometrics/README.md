# Publication evidence — Valério Rodrigues de Souza Neto

Updated 29 December 2026. A reproducible, CV-based publication dashboard. This is a static page: no server, database, API, R installation or Quarto installation is required to publish the generated version.

## Publish on GitHub Pages (recommended)

1. Create a new repository (for example, `publication-evidence`) or use a dedicated folder in your existing GitHub Pages repository.
2. Copy these files into the repository, preserving the folder structure. To add this as one page of an existing site, copy the generated `index.html`, `assets/`, and `data/` into a subfolder such as `bibliometrics/` in the existing published site. Do not overwrite your existing homepage.
3. Commit the files and enable **Settings → Pages → Deploy from a branch** with the appropriate published branch and folder. A `.nojekyll` file is included for the standalone repo.
4. The standalone page's entry point is `index.html`. For a subfolder use its path, e.g. `/bibliometrics/`.

The page has a searchable, filterable publication table and downloadable CSV. Open `preview.html` independently to review an identical self-contained page before publishing. To avoid duplication in the published repository, you may omit the offline preview file.

## Alternative formats

- `bibliometrics.md` is a plain GitHub Markdown page with all charts (relative paths to the assets), a detailed publication table and methodological notes. This needs no generator.
- `index.qmd` plus `_quarto.yml` is an optional Quarto website version. Install Quarto and run `quarto render` from the project directory to generate a site in `_site/`. It consumes the same prebuilt plots and does not require R or a Jupyter kernel. Quarto was not installed in the build environment, so the optional Quarto render has not been tested; the static HTML is the validated publishing path.

## Update the evidence

1. Edit `data/publications.csv` (one output per row). Keep the fields and category names consistent with the existing records. Use a blank for any journal metric or link not supplied.
2. Update `data/snapshot.json` to reflect the new date and CV-reported citation indicators.
3. Install Python 3 and run:

```bash
python -m pip install -r requirements.txt
python scripts/build.py
```

This regenerates the charts, static HTML, offline preview, plain Markdown, and Quarto source. Upload the updated generated files to GitHub.

### Interpretation

The 29 December snapshot includes 24 academic and educational outputs, 17 journal-based outputs (15 articles plus one correspondence and one rejoinder), and seven ABDC A/A* journal contributions (six as first author, including the A* rejoinder). Citation count (331) and h-index (8) come from the supplied CV; they are not independently checked or calculated. Ranking editions and IF reference years are not available. Do not treat journal-level metrics as article-level impact. The date of each work follows the provided publication list, not DOI-stamped online-first dates. No missing DOI or author lists have been reconstructed.
