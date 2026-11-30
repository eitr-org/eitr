CREATE TABLE IF NOT EXISTS items (item TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS voters (voter TEXT PRIMARY KEY) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS votes (
    item TEXT NOT NULL, voter TEXT NOT NULL, stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    PRIMARY KEY (item, voter)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS summaries (
    item TEXT PRIMARY KEY, total INTEGER NOT NULL CHECK (total >= 0), count INTEGER NOT NULL CHECK (count >= 0)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS ip_days (
    day TEXT NOT NULL, ip TEXT NOT NULL, requests INTEGER NOT NULL, new_voters INTEGER NOT NULL,
    PRIMARY KEY (day, ip)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS voter_days (
    day TEXT NOT NULL, voter TEXT NOT NULL, changes INTEGER NOT NULL,
    PRIMARY KEY (day, voter)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS global_days (day TEXT PRIMARY KEY, requests INTEGER NOT NULL) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS publication (
    id INTEGER PRIMARY KEY CHECK (id = 1), version INTEGER NOT NULL DEFAULT 0,
    exported INTEGER NOT NULL DEFAULT -1, refreshed INTEGER NOT NULL DEFAULT 0,
    lease INTEGER NOT NULL DEFAULT 0
);
INSERT OR IGNORE INTO publication (id) VALUES (1);

-- One D1 statement owns admission and mutation, including concurrent requests.
CREATE VIEW IF NOT EXISTS submit_vote AS
SELECT '' AS item, '' AS voter, 0 AS stars, '' AS day, '' AS ip;

CREATE TRIGGER IF NOT EXISTS accept_vote INSTEAD OF INSERT ON submit_vote BEGIN
    SELECT CASE
        WHEN NOT EXISTS (SELECT 1 FROM items WHERE item = NEW.item) THEN RAISE(ABORT, 'rating_unknown')
        WHEN (SELECT requests FROM ip_days WHERE day = NEW.day AND ip = NEW.ip) >= 30
            THEN RAISE(ABORT, 'rating_ip')
        WHEN NEW.stars > 0 AND NOT EXISTS (SELECT 1 FROM voters WHERE voter = NEW.voter)
            AND (SELECT new_voters FROM ip_days WHERE day = NEW.day AND ip = NEW.ip) >= 3
            THEN RAISE(ABORT, 'rating_ip')
        WHEN (SELECT changes FROM voter_days WHERE day = NEW.day AND voter = NEW.voter) >= 50
            AND NEW.stars != COALESCE((SELECT stars FROM votes WHERE item = NEW.item AND voter = NEW.voter), 0)
            THEN RAISE(ABORT, 'rating_voter')
        WHEN (SELECT requests FROM global_days WHERE day = NEW.day) >= 5000
            THEN RAISE(ABORT, 'rating_global')
    END;

    INSERT INTO ip_days VALUES (NEW.day, NEW.ip, 1,
        NEW.stars > 0 AND NOT EXISTS (SELECT 1 FROM voters WHERE voter = NEW.voter))
    ON CONFLICT (day, ip) DO UPDATE SET requests = requests + 1, new_voters = new_voters + excluded.new_voters;
    INSERT INTO global_days VALUES (NEW.day, 1)
    ON CONFLICT (day) DO UPDATE SET requests = requests + 1;

    INSERT INTO voter_days SELECT NEW.day, NEW.voter, 1
    WHERE NEW.stars != COALESCE((SELECT stars FROM votes WHERE item = NEW.item AND voter = NEW.voter), 0)
    ON CONFLICT (day, voter) DO UPDATE SET changes = changes + 1;

    UPDATE publication SET version = version + 1 WHERE id = 1
        AND NEW.stars != COALESCE((SELECT stars FROM votes WHERE item = NEW.item AND voter = NEW.voter), 0);
    INSERT OR IGNORE INTO summaries SELECT NEW.item, 0, 0 WHERE NEW.stars > 0;
    UPDATE summaries
    SET total = total + NEW.stars - COALESCE((SELECT stars FROM votes WHERE item = NEW.item AND voter = NEW.voter), 0),
        count = count + (NEW.stars > 0) - EXISTS (SELECT 1 FROM votes WHERE item = NEW.item AND voter = NEW.voter)
    WHERE item = NEW.item
      AND NEW.stars != COALESCE((SELECT stars FROM votes WHERE item = NEW.item AND voter = NEW.voter), 0);
    DELETE FROM summaries WHERE item = NEW.item AND count = 0;

    INSERT OR IGNORE INTO voters SELECT NEW.voter WHERE NEW.stars > 0;
    DELETE FROM votes WHERE item = NEW.item AND voter = NEW.voter AND NEW.stars = 0;
    INSERT INTO votes SELECT NEW.item, NEW.voter, NEW.stars WHERE NEW.stars > 0
    ON CONFLICT (item, voter) DO UPDATE SET stars = excluded.stars WHERE stars != excluded.stars;
END;
