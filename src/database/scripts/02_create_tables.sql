CREATE TABLE IF NOT EXISTS financials.companies (
    company_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL CHECK (btrim(name) <> ''),
    ticker text CHECK (ticker = upper(ticker)),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS financials.reports(
    report_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    company_id bigint NOT NULL REFERENCES financials.companies ON DELETE CASCADE,
    fiscal_year smallint NOT NULL CHECK (fiscal_year BETWEEN 1900 AND 2100),
    period_end_date date,
    currency text NOT NULL CHECK (currency ~ '^[A-Z]{3}$'),
    reporting_unit text NOT NULL CHECK (reporting_unit IN ('units', 'thousands', 'millions', 'billions')),
    source_file text NOT NULL,
    validation_warnings text[] NOT NULL DEFAULT '{}',
    extraction_model text,
    loaded_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(company_id, fiscal_year)
);

CREATE TABLE IF NOT EXISTS financials.financial_statements(
    report_id bigint PRIMARY KEY REFERENCES financials.reports ON DELETE CASCADE,

    --income statement
    revenue numeric,
    cost_of_revenue numeric CHECK (cost_of_revenue >= 0),
    gross_profit numeric,
    operating_expenses numeric,
    operating_income numeric,
    net_income numeric,
    earnings_per_share numeric, 

    --balance sheet
    total_assets numeric CHECK (total_assets >= 0),
    total_liabilities numeric CHECK (total_liabilities >= 0),
    total_equity numeric,
    total_debt numeric CHECK (total_debt >= 0),
    cash_and_equivalents numeric CHECK (cash_and_equivalents >= 0),
    current_assets numeric CHECK (current_assets >= 0),
    retained_earnings numeric,

    -- cashflow statement
    operating_cash_flow numeric,
    investing_cash_flow numeric,
    financing_cash_flow numeric,
    capital_expenditure numeric CHECK (capital_expenditure >= 0)
);


CREATE TABLE IF NOT EXISTS financials.key_factors(
    report_id bigint NOT NULL REFERENCES financials.reports ON DELETE CASCADE,
    factor_number smallint NOT NULL CHECK (factor_number >= 1),
    category text NOT NULL CHECK (category IN (
        'business',
        'revenue_driver',
        'segment',
        'prior_year_comparison',
        'profitability',
        'liquidity',
        'cash_flow',
        'capital_allocation',
        'notable_item',
        'outlook',
        'risk'
    )),
    statement text NOT NULL CHECK (btrim(statement) <> ''),
    source_section text NOT NULL,
    PRIMARY KEY (report_id, factor_number)
);


CREATE TABLE IF NOT EXISTS financials.summaries(
    report_id bigint PRIMARY KEY REFERENCES financials.reports ON DELETE CASCADE,
    executive_summary text NOT NULL,
    business_overview text NOT NULL,
    revenue_drivers text NOT NULL,
    profitability_analysis text NOT NULL,
    liquidity_and_solvency text NOT NULL,
    cash_flow_analysis text NOT NULL,
    segment_performance text,
    capital_allocation text NOT NULL,
    notable_items text[],
    future_outlook text NOT NULL,
    summary_model text,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS financials.insights(
    report_id bigint NOT NULL REFERENCES financials.summaries ON DELETE CASCADE,
    insight_number smallint NOT NULL CHECK (insight_number >= 1),
    statement text NOT NULL CHECK (btrim(statement) <> ''),
    direction text NOT NULL CHECK (direction IN ('positive', 'negative', 'neutral')),
    metrics text[] NOT NULL CHECK (cardinality(metrics) > 0),
    evidence text[] NOT NULL CHECK (cardinality(evidence) > 0),
    PRIMARY KEY (report_id, insight_number)
);