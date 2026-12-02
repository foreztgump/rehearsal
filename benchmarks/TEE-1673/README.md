# TEE-1673: verify-build.sh Check B on a short-answer bait

Host fedora-cf, Ollama 0.40.19 (`version.txt`), gate head in `head.txt`. `job.sh` is the run:
it pulls each tag, builds the Modelfile rungs under their real names, runs
`ollama/verify-build.sh` three times per tag, then runs the real `ollama/pull-and-pin.sh`.

- `matrix.txt` is the table: tag, run, PASS/FAIL, done_reason and reply head.
- `gate-raw.log` holds the gate's full output per run.
- `pin.err`, `pin.out`, `env-pinned.txt`, `list-final.txt` are the pull-and-pin run.
