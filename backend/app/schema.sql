CREATE TABLE IF NOT EXISTS links (
    code       text PRIMARY KEY,  -- PRIMARY KEY means: always present, never repeated
    url        text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
