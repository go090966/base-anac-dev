-- ═══════════════════════════════════════════════════
-- PT Transparency Platform — PostgreSQL Init
-- ═══════════════════════════════════════════════════

-- Audit log
CREATE TABLE IF NOT EXISTS audit_log (
    id          BIGSERIAL PRIMARY KEY,
    timestamp   TIMESTAMPTZ NOT NULL DEFAULT now(),
    user_id     VARCHAR(100),
    action      VARCHAR(50) NOT NULL,
    resource    VARCHAR(50) NOT NULL,
    resource_id VARCHAR(200),
    details     JSONB,
    ip_address  INET
);

CREATE INDEX idx_audit_log_timestamp ON audit_log(timestamp DESC);
CREATE INDEX idx_audit_log_action ON audit_log(action);
CREATE INDEX idx_audit_log_resource ON audit_log(resource, resource_id);

-- Job tracking
CREATE TABLE IF NOT EXISTS jobs (
    id          VARCHAR(50) PRIMARY KEY,
    type        VARCHAR(50) NOT NULL,
    collection_id VARCHAR(50),
    status      VARCHAR(20) NOT NULL DEFAULT 'pending',
    progress    INTEGER DEFAULT 0,
    total_items INTEGER,
    processed   INTEGER DEFAULT 0,
    errors      INTEGER DEFAULT 0,
    error_details JSONB,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    log         TEXT[]
);

CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_collection ON jobs(collection_id);
CREATE INDEX idx_jobs_type ON jobs(type);
