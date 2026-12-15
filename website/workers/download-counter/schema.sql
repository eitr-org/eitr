CREATE TABLE IF NOT EXISTS downloads (
  day TEXT NOT NULL,
  file TEXT NOT NULL,
  count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(day, file)
);

CREATE TABLE IF NOT EXISTS update_checks (
  day TEXT NOT NULL,
  channel TEXT NOT NULL CHECK(channel IN ('stable', 'testing')),
  count INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY(day, channel)
);
