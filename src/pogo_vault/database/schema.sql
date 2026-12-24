CREATE TABLE IF NOT EXISTS pokemon (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cp INTEGER NOT NULL,
    hp INTEGER NOT NULL,
    lucky INTEGER NOT NULL DEFAULT 0,
    iv_attack INTEGER NOT NULL,
    iv_defense INTEGER NOT NULL,
    iv_stamina INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_pokemon_name ON pokemon(name);
CREATE INDEX IF NOT EXISTS idx_pokemon_cp ON pokemon(cp);