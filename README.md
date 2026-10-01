# SharePoint JSON Wrapper (Bonzai 2013 POC)

Proof of concept for pulling content out of a legacy SharePoint 2013 site with no modern API access. It authenticates with NTLM, scrapes one page, then calls the SharePoint REST API for specific list items and saves everything as JSON with full URLs. (WIP)

## What it does

One run handles both phases:

- **Phase 1:** downloads the page set in `PHASE1_PAGE_URL`, pulls out the page text, links, and images, converts relative paths to full URLs, and saves to `output/phase1_page_scrape.json`.
- **Phase 2:** reads list GUID / item ID pairs from `input/endpoints.json`, calls `/_api/Web/Lists(guid'...')/Items(id)/FieldValuesAsText` for each, and saves the field data plus normalized `file_url` / `owl_link` to `output/phase2_batch.json`.

The `output/` folder is created automatically and is not tracked in Git.

## Setup

1. Clone the repo.
2. Copy `.env.example` to `.env` and fill in your values.
3. Edit `input/endpoints.json` with the list GUIDs and item IDs you want to fetch. These were found manually using browser dev tools (network requests) and the page source.

## Run

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Example output

See `examples/` for trimmed sample output from each phase (fake data).

## Notes

- `main.py` uses `verify=False`. Only use it in secure, internal test environments.
- Known limitations: GUIDs and item IDs are entered by hand, Phase 1 handles one page per run, and errors print to the console rather than a log file.
