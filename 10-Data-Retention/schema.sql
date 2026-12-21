PRAGMA foreign_keys=ON;
CREATE TABLE assessment(cutoff TEXT NOT NULL) STRICT;
CREATE TABLE cases(
    case_id TEXT PRIMARY KEY, record_class TEXT NOT NULL CHECK(record_class IN ('support','identity')),
    closed_at TEXT NOT NULL
) STRICT;
CREATE TABLE policy(
    rule_id TEXT PRIMARY KEY, record_class TEXT NOT NULL CHECK(record_class IN ('support','identity')),
    copy_name TEXT NOT NULL CHECK(copy_name IN ('primary','index','archive')),
    days INTEGER NOT NULL CHECK(days>0 AND days<=365), UNIQUE(record_class,copy_name)
) STRICT;
CREATE TABLE holds(
    hold_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases,
    copy_scope TEXT NOT NULL CHECK(copy_scope IN ('primary','index','archive','all')),
    started_at TEXT NOT NULL, released_at TEXT,
    CHECK(released_at IS NULL OR started_at<released_at)
) STRICT;
CREATE TABLE events(
    event_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases,
    copy_name TEXT NOT NULL CHECK(copy_name IN ('primary','index','archive')),
    outcome TEXT NOT NULL CHECK(outcome IN ('requested','failed','confirmed')),
    at_time TEXT NOT NULL, UNIQUE(case_id,copy_name)
) STRICT;
CREATE TABLE observations(
    read_id TEXT PRIMARY KEY, case_id TEXT NOT NULL REFERENCES cases,
    copy_name TEXT NOT NULL CHECK(copy_name IN ('primary','index','archive')),
    state TEXT NOT NULL CHECK(state IN ('present','absent')),
    observed_at TEXT NOT NULL, UNIQUE(case_id,copy_name)
) STRICT;
