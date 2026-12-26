# PS5 payloads

A custom source for [PS5 Payload Manager](https://github.com/itsPLK/ps5-payload-manager).

- `payloads.json`: the list that the app reads.
- `update.py`: gets the latest release of each payload from GitHub.
- `.github/workflows/update.yml`: runs `update.py` each day.

The payloads are the work of their authors. This repo only links to their releases.

## Add a payload

1. Copy an entry in `payloads.json`.
2. Change `id`, `name`, `filename`, `description`, `category`, `author` and `source`.
3. Make sure that `filename` is the exact name of the file in the GitHub release.
4. Run `python update.py`. It fills in `url`, `version`, `last_update` and `checksum`.

## Lock a version

Add the `id` of the payload to `PINNED` in `update.py`.
