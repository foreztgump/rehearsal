# Knowledge-base upload

The user attaches PDF, TXT, MD or DOCX reference files on the setup screen or in a session. Files over 25 MB are rejected in the browser. After Start, the files stream to the agent, which ingests them and grounds its replies in them.

## Sub-features

- `kb-queue`: a chosen file appears in the list with a `remove` button.
- `kb-oversize`: a file over 25 MB shows `"<name>" is over 25 MB — upload a smaller file` and is not queued.
- `kb-remove`: `remove` drops the file from the list.
- `kb-ingest`: after Start, the agent reports ingest status, and a reply quotes the document. This needs tier 3.

## How to get to it (user POV)

- Setup screen: click or drop on `Drop a PDF, TXT, MD or DOCX`.
- In a session: the `Knowledge base` panel in Settings.

## Driving it with Playwright

Preconditions:

- Tier 2 for queue, oversize and remove. Tier 3 for ingest.
- A small `.md` fixture made in the run's evidence dir, for example `kb-sample.md` holding a unique sentinel phrase.

- **Queue.** `page.set_input_files('input[type=file]', '<path>/kb-sample.md')`. The list shows `kb-sample.md` with `remove`.
- **Oversize.** Set a file over 25 MB, for example one made by `truncate -s 26M big.txt`. The error text above appears and the list does not grow.
- **Remove.** Click `remove`. The list is empty.
- **Ingest (tier 3).** Queue the file, `Start session`, then ask about the sentinel phrase. The agent's reply contains it, and `docker compose logs agent` shows the KB ingest.
- **Proof.** Screenshots of the list and of the error, plus the transcript line with the sentinel for tier 3.

## Gotchas

- The file input is hidden. Use `set_input_files`, not a click, unless you're driving a real file chooser.
- Dropping a file outside the dropzone makes the browser navigate to it and unmounts the app.
- A queued file is not ingested proof. Ingest only happens after Start, with an agent.
