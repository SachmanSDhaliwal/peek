CREATE TABLE IF NOT EXISTS links (
    code       text PRIMARY KEY,  -- PRIMARY KEY means: always present, never repeated
    url        text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- Added later, so tables made before this get the column too.
ALTER TABLE links ADD COLUMN IF NOT EXISTS clicks bigint NOT NULL DEFAULT 0;
ALTER TABLE links ADD COLUMN IF NOT EXISTS disabled boolean NOT NULL DEFAULT false;
