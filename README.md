# pogo-vault <img src="./doc/pika.gif" width="36" />

Reads Pokémon GO appraisal screen recordings, stores each Pokémon's name, HP, IVs and lucky flag, and turns a plain-English request into a search string you can paste into the in-game search bar.

## Setup

Requirements:

- [uv](https://docs.astral.sh/uv/) for Python and dependency management
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on the system (`pytesseract` calls it)
- A Groq API key, exported as `GROQ_API_KEY`
- Network access the first time you run a query (the CP multiplier table is fetched from a URL)

```bash
# Install Tesseract (macOS example)
brew install tesseract

# Set your Groq key for the current shell
cp .env.example .env
sed -i '' 's/^GROQ_API_KEY=.*/GROQ_API_KEY=your_api_key_here/' .env

# Create the environment and install dependencies
make install
```

## Running

Run `make` on its own to list every target.

| Command | What it does |
| --- | --- |
| `make install` | Set up the environment (same as `make sync`) |
| `make sync` | Sync the environment with `uv.lock` |
| `make lock` | Update `uv.lock` |
| `make upgrade` | Upgrade dependencies and sync |
| `make test` | Run the test suite |
| `make format` | Format code with Ruff |
| `make format-check` | Check formatting without changing files |
| `make ingest RECORDING=path/to/video.mp4` | Ingest one appraisal screen recording |
| `make query REQUEST="..." INVENTORY=inventory.db` | Turn a request into a search string |

### Ingest

Pass one screen recording per run:

```bash
make ingest RECORDING=recordings/appraisals.mov
```

### Query

`REQUEST` and `INVENTORY` are both required.

```bash
make query REQUEST="give me three of the weakest pokemon" INVENTORY=inventory.db
```

Print the search string, or write it to a text file with `EXPORT`:

```bash
# Print to the terminal
make query REQUEST="clear out weak duplicates but keep PvP picks" INVENTORY=inventory.db

# Write to query.txt
make query REQUEST="clear out weak duplicates but keep PvP picks" INVENTORY=inventory.db EXPORT=query.txt
```

### More example requests

```bash
make query REQUEST="all lucky pokemon" INVENTORY=inventory.db
make query REQUEST="goodra with attack 13 or higher, not lucky" INVENTORY=inventory.db
make query REQUEST="pokemon with cp between 1000 and 1500 that aren't lucky" INVENTORY=inventory.db
```

Check the output against your inventory before you transfer or release anything. The search string syntax comes from a community guide and is not verified against the live game.

### Tests

```bash
make test
```

Tests that need screenshots, recordings or the CP table skip when those files are missing.

## Limitations

- **No nicknames.** Matching uses the species name, so a nicknamed Pokémon can't be matched by its nickname.
- **No persistent identity.** Pokémon aren't tracked by their in-game ID, so the tool can't detect when a Pokémon changes or has been transferred.
- **Other stats aren't read.** Size, height, encounter type and similar fields are not extracted.
- **CP and CPM are estimated.** The CP multiplier is inferred from HP and IVs. When more than one level matches the HP, the level and CP can be ambiguous, and the tool stores the CP only when all matching levels agree.
- **Regional forms are not separated.** A Hisuian Pokémon and its regular form share a species name, so base stats for one can be applied to the other.
- **Search syntax is unverified in-game.** The tokens come from a community cheat sheet. Test a generated query in the game before relying on it.
- **Search may only cover storage.** Some search filters only apply to Pokémon in storage.