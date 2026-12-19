# BurnPlays live alerts

Checks the BurnPlays YouTube channel about every 5 minutes and posts to Discord once when a stream starts.

- `check_live.py` finds a running stream and posts the link, pinging the Live Ping role.
- `last_live.json` stores the last announced stream, so each stream is posted once.
- The Discord webhook is stored in the `DISCORD_WEBHOOK` repository secret. Never commit it.

To send a test message, open **Actions > Live alerts > Run workflow** and tick **Send a test message**.

Run the tests with `python -m unittest`.
