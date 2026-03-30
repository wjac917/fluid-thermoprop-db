-- ============================================================================
-- 流体热物性文献数据库 (FTPLD) - PostgreSQL Schema
-- Version: 1.0.0
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. reference — 文献信息
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS reference (
    id              SERIAL PRIMARY KEY,
    doi             VARCHAR(255) UNIQUE,
    title           TEXT NOT NULL,
    authors         TEXT,
    journal         VARCHAR(255),
    year            INTEGER CHECK (year >= 1800 AND year <= 2100),
    volume          VARCHAR(20),
    issue           VARCHAR(20),
    pages           VARCHAR(50),
    document_type   VARCHAR(20) CHECK (document_type IN ('experimental', 'review', 'assessment', 'reanalysis')),
    pdf_path        TEXT,
    is_extracted    BOOLEAN NOT NULL DEFAULT false,
    notes           TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT now(),
    updated_at      TIMESTAMP
);

CREATE INDEX idx_reference_doi ON reference(doi);
CREATE INDEX idx_reference_journal ON reference(journal);
CREATE INDEX idx_reference_year ON reference(year);
CREATE INDEX idx_reference_document_type ON reference(document_type);

-- ----------------------------------------------------------------------------
-- 2. substance — 纯物质
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS substance (
    id                  SERIAL PRIMARY KEY,
    standard_name        VARCHAR(255) NOT NULL UNIQUE,
    aliases             TEXT,
    cas                 VARCHAR(20) UNIQUE,
    formula             VARCHAR(100),
    inchi_key           VARCHAR(30) UNIQUE,
    smiles              VARCHAR(255),
    category            VARCHAR(50),
    molecular_weight    DECIMAL(10,6),
    created_at          TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_substance_cas ON substance(cas);
CREATE INDEX idx_substance_formula ON substance(formula);
CREATE INDEX idx_substance_inchi ON substance(inchi_key);
CREATE INDEX idx_substance_category ON substance(category);

-- ----------------------------------------------------------------------------
-- 3. system_substance — 体系-物质关联表（M:N）
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS system_substance (
    id              SERIAL PRIMARY KEY,
    system_id       INTEGER NOT NULL,
    substance_id    INTEGER NOT NULL,
    mole_fraction   DECIMAL(12,8),
    mass_fraction   DECIMAL(12,8),
    volume_fraction DECIMAL(12,8),
    role            VARCHAR(20) DEFAULT 'component' CHECK (role IN ('component', 'solvent', 'solute', 'additive')),
    FOREIGN KEY (substance_id) REFERENCES substance(id) ON DELETE RESTRICT
);

CREATE INDEX idx_system_substance_system ON system_substance(system_id);
CREATE INDEX idx_system_substance_substance ON system_substance(substance_id);

-- ----------------------------------------------------------------------------
-- 4. system_definition — 体系定义
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS system_definition (
    id                      SERIAL PRIMARY KEY,
    system_name             VARCHAR(255),
    system_type             VARCHAR(20) NOT NULL CHECK (system_type IN ('pure', 'binary', 'ternary', 'quaternary', 'solution')),
    primary_substance_id    INTEGER REFERENCES substance(id) ON DELETE RESTRICT,
    composition_description TEXT,
    composition_json        JSONB,
    nominal_mole_fraction   JSONB,
    measured_mole_fraction  JSONB,
    is_azeotropic          BOOLEAN NOT NULL DEFAULT false,
    notes                  TEXT,
    created_at              TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_system_primary ON system_definition(primary_substance_id);
CREATE INDEX idx_system_type ON system_definition(system_type);

-- ----------------------------------------------------------------------------
-- 5. sample — 样品信息
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sample (
    id              SERIAL PRIMARY KEY,
    system_id       INTEGER NOT NULL REFERENCES system_definition(id) ON DELETE RESTRICT,
    sample_name     VARCHAR(255),
    purity          DECIMAL(8,6),
    purity_type     VARCHAR(20) CHECK (purity_type IN ('mass_fraction', 'mole_fraction', 'purity_percent')),
    supplier        VARCHAR(255),
    water_content   DECIMAL(12,4),
    impurity_note   TEXT,
    pretreatment    TEXT,
    degassing       TEXT,
    drying          TEXT,
    notes           TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_sample_system ON sample(system_id);

-- ----------------------------------------------------------------------------
-- 6. property_definition — 物性定义
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS property_definition (
    id                  SERIAL PRIMARY KEY,
    code                VARCHAR(50) NOT NULL UNIQUE,
    symbol              VARCHAR(20),
    chinese_name        VARCHAR(100),
    english_name        VARCHAR(100),
    property_group      VARCHAR(50) CHECK (property_group IN ('thermal', 'transport', 'thermo', 'pvt', 'interfacial', 'other')),
    default_si_unit     VARCHAR(50),
    default_si_unit_symbol VARCHAR(30),
    is_extensive       BOOLEAN,
    is_molar           BOOLEAN DEFAULT false,
    notes              TEXT
);

CREATE INDEX idx_property_group ON property_definition(property_group);

-- ----------------------------------------------------------------------------
-- 7. experiment_series — 实验系列
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS experiment_series (
    id                  SERIAL PRIMARY KEY,
    reference_id        INTEGER NOT NULL REFERENCES reference(id) ON DELETE RESTRICT,
    system_id          INTEGER REFERENCES system_definition(id) ON DELETE RESTRICT,
    sample_id          INTEGER REFERENCES sample(id) ON DELETE SET NULL,
    property_id         VARCHAR(50) NOT NULL REFERENCES property_definition(code),
    series_description  TEXT,
    method_name        VARCHAR(100),
    apparatus           VARCHAR(255),
    source_type        VARCHAR(30) NOT NULL CHECK (source_type IN ('table', 'figure_digitized', 'calculated', 'supplementary', 'text')),
    source_locator     VARCHAR(255),
    phase_region       VARCHAR(50),
    temperature_range  VARCHAR(100),
    pressure_range     VARCHAR(100),
    notes              TEXT,
    is_pvt_series      BOOLEAN NOT NULL DEFAULT false,
    created_at         TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_series_reference ON experiment_series(reference_id);
CREATE INDEX idx_series_system ON experiment_series(system_id);
CREATE INDEX idx_series_sample ON experiment_series(sample_id);
CREATE INDEX idx_series_property ON experiment_series(property_id);
CREATE INDEX idx_series_phase ON experiment_series(phase_region);
CREATE INDEX idx_series_source_type ON experiment_series(source_type);

-- ----------------------------------------------------------------------------
-- 8. state_point — 状态点
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS state_point (
    id                      SERIAL PRIMARY KEY,
    series_id               INTEGER NOT NULL REFERENCES experiment_series(id) ON DELETE CASCADE,
    temperature             DECIMAL(14,6),
    temperature_original    DECIMAL(14,6),
    temperature_unit        VARCHAR(20),
    pressure                DECIMAL(14,6),
    pressure_original       DECIMAL(14,6),
    pressure_unit           VARCHAR(20),
    density                 DECIMAL(14,6),
    density_original        DECIMAL(14,6),
    density_unit            VARCHAR(30),
    phase_label             VARCHAR(30),
    composition_basis       VARCHAR(20) CHECK (composition_basis IN ('mole', 'mass', 'volume')),
    composition_json        JSONB,
    along_saturation_line   BOOLEAN NOT NULL DEFAULT false,
    equilibrium_flag       VARCHAR(20) CHECK (equilibrium_flag IN ('saturation', 'bubble', 'dew', 'none')),
    notes                   TEXT,
    created_at              TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_state_series ON state_point(series_id);
CREATE INDEX idx_state_phase ON state_point(phase_label);
CREATE INDEX idx_state_saturation ON state_point(along_saturation_line);

-- ----------------------------------------------------------------------------
-- 9. measurement_value — 测量值
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS measurement_value (
    id                  SERIAL PRIMARY KEY,
    series_id           INTEGER NOT NULL REFERENCES experiment_series(id) ON DELETE CASCADE,
    state_point_id      INTEGER REFERENCES state_point(id) ON DELETE SET NULL,
    property_id         VARCHAR(50) NOT NULL REFERENCES property_definition(code),
    raw_value           DECIMAL(20,8) NOT NULL,
    raw_unit            VARCHAR(30) NOT NULL,
    normalized_value    DECIMAL(20,8),
    normalized_unit     VARCHAR(30),
    uncertainty_abs     DECIMAL(12,6),
    uncertainty_rel     DECIMAL(8,6),
    uncertainty_unit    VARCHAR(30),
    coverage_factor     DECIMAL(4,2),
    reported_by_author  BOOLEAN DEFAULT true,
    derived_by_curator  BOOLEAN DEFAULT false,
    quality_grade       VARCHAR(1) CHECK (quality_grade IN ('A', 'B', 'C', 'D')),
    outlier_flag        BOOLEAN NOT NULL DEFAULT false,
    curation_note       TEXT,
    source_page         VARCHAR(50),
    source_table        VARCHAR(50),
    source_figure       VARCHAR(50),
    created_at          TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_mv_series ON measurement_value(series_id);
CREATE INDEX idx_mv_state ON measurement_value(state_point_id);
CREATE INDEX idx_mv_property ON measurement_value(property_id);
CREATE INDEX idx_mv_grade ON measurement_value(quality_grade);
CREATE INDEX idx_mv_normalized ON measurement_value(normalized_value);

-- ----------------------------------------------------------------------------
-- 10. pvt_series — PVT 系列（独立建模）
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pvt_series (
    id                      SERIAL PRIMARY KEY,
    experiment_series_id     INTEGER NOT NULL REFERENCES experiment_series(id) ON DELETE CASCADE,
    variable_format         VARCHAR(20) NOT NULL CHECK (variable_format IN ('T_P_rho', 'T_rho_P', 'P_T_rho', 'P_rho_T', 'rho_T_P', 'rho_P_T')),
    temperature_unit        VARCHAR(20) NOT NULL DEFAULT 'K',
    pressure_unit           VARCHAR(20) NOT NULL DEFAULT 'MPa',
    density_unit            VARCHAR(20) NOT NULL DEFAULT 'kg/m3',
    notes                   TEXT,
    created_at              TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_pvt_series_experiment ON pvt_series(experiment_series_id);

-- ----------------------------------------------------------------------------
-- 11. pvt_point — PVT 数据点
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pvt_point (
    id                  SERIAL PRIMARY KEY,
    pvt_series_id       INTEGER NOT NULL REFERENCES pvt_series(id) ON DELETE CASCADE,
    temperature         DECIMAL(14,6) NOT NULL,
    pressure            DECIMAL(14,6),
    density             DECIMAL(14,6),
    quality_grade       VARCHAR(1) CHECK (quality_grade IN ('A', 'B', 'C', 'D')),
    uncertainty_t       DECIMAL(10,4),
    uncertainty_p       DECIMAL(10,4),
    uncertainty_rho     DECIMAL(10,4),
    source_locator      VARCHAR(255),
    curation_note       TEXT,
    created_at          TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_pvt_point_series ON pvt_point(pvt_series_id);

-- ----------------------------------------------------------------------------
-- 12. curation_task — 录入任务跟踪
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS curation_task (
    id              SERIAL PRIMARY KEY,
    reference_id    INTEGER NOT NULL REFERENCES reference(id) ON DELETE CASCADE,
    curator         VARCHAR(100),
    task_status     VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (task_status IN ('pending', 'in_progress', 'completed', 'verified')),
    version         INTEGER NOT NULL DEFAULT 1,
    started_at      TIMESTAMP,
    completed_at    TIMESTAMP,
    notes           TEXT,
    created_at      TIMESTAMP NOT NULL DEFAULT now()
);

CREATE INDEX idx_curation_reference ON curation_task(reference_id);
CREATE INDEX idx_curation_status ON curation_task(task_status);

-- ----------------------------------------------------------------------------
-- 13. audit_log — 审计日志
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
    id              SERIAL PRIMARY KEY,
    table_name      VARCHAR(50) NOT NULL,
    record_id       INTEGER,
    operation       VARCHAR(20) NOT NULL CHECK (operation IN ('INSERT', 'UPDATE', 'DELETE')),
    field_changed   VARCHAR(100),
    old_value       TEXT,
    new_value       TEXT,
    curator         VARCHAR(100),
    operation_time  TIMESTAMP NOT NULL DEFAULT now(),
    reason          TEXT
);

CREATE INDEX idx_audit_table ON audit_log(table_name);
CREATE INDEX idx_audit_operation ON audit_log(operation);
CREATE INDEX idx_audit_time ON audit_log(operation_time);

-- ----------------------------------------------------------------------------
-- 触发器：updated_at 自动更新
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_reference_updated_at
    BEFORE UPDATE ON reference
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ----------------------------------------------------------------------------
-- 视图：方便查询的标准化视图
-- ----------------------------------------------------------------------------
CREATE OR REPLACE VIEW v_measurement_complete AS
SELECT
    mv.id,
    r.doi,
    r.title AS literature_title,
    r.year,
    s.standard_name AS substance_name,
    pd.code AS property_code,
    pd.chinese_name AS property_name,
    sp.temperature AS temp_K,
    sp.pressure AS pressure_Pa,
    sp.density AS density_kg_m3,
    sp.phase_label,
    mv.raw_value,
    mv.raw_unit,
    mv.normalized_value,
    mv.normalized_unit,
    mv.uncertainty_abs,
    mv.uncertainty_rel,
    mv.quality_grade,
    mv.outlier_flag,
    es.source_type,
    es.source_locator,
    es.method_name
FROM measurement_value mv
JOIN experiment_series es ON mv.series_id = es.id
JOIN reference r ON es.reference_id = r.id
JOIN property_definition pd ON mv.property_id = pd.code
LEFT JOIN state_point sp ON mv.state_point_id = sp.id
LEFT JOIN system_definition sd ON es.system_id = sd.id
LEFT JOIN substance s ON sd.primary_substance_id = s.id;

-- ----------------------------------------------------------------------------
-- 安全设置（按需调整）
-- ----------------------------------------------------------------------------
-- ALTER DATABASE thermoprop SET search_path TO public, ftpld;
-- REVOKE ALL ON ALL TABLES IN SCHEMA public FROM PUBLIC;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ftpld_app;
