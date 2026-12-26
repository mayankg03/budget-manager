-- =====================================================================
-- Budget Manager: Unified Idempotent Supabase Cloud Schema
-- Paste and execute this script directly inside your Supabase SQL Editor.
-- =====================================================================

CREATE TABLE IF NOT EXISTS public.transactions (
    id UUID PRIMARY KEY,
    amount NUMERIC(12, 2) NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('EXPENSE', 'INCOME', 'LENT', 'BORROWED')),
    category TEXT NOT NULL,
    sub_category TEXT,
    sub_detail TEXT,
    custom_reason TEXT,
    counterparty TEXT,
    location TEXT,
    payment_mode TEXT NOT NULL DEFAULT 'UPI',
    date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT TIMEZONE('utc', NOW()),
    is_settled BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS public.budgets (
    month TEXT PRIMARY KEY,
    cap_amount NUMERIC(12, 2) NOT NULL DEFAULT 10000.00,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT TIMEZONE('utc', NOW())
);

CREATE TABLE IF NOT EXISTS public.categories (
    id UUID PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    is_default BOOLEAN NOT NULL DEFAULT FALSE,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT TIMEZONE('utc', NOW())
);

-- Backward-Compatible Column Migrations
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'transactions' AND column_name = 'sub_category') THEN
        ALTER TABLE public.transactions ADD COLUMN sub_category TEXT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'transactions' AND column_name = 'sub_detail') THEN
        ALTER TABLE public.transactions ADD COLUMN sub_detail TEXT;
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_name = 'transactions' AND column_name = 'is_settled') THEN
        ALTER TABLE public.transactions ADD COLUMN is_settled BOOLEAN NOT NULL DEFAULT FALSE;
    END IF;
END $$;

-- Row Level Security (RLS) Permissive Access Rules
ALTER TABLE public.transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.budgets ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.categories ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Public Anon Transactions Full Access" ON public.transactions;
CREATE POLICY "Public Anon Transactions Full Access" ON public.transactions
    FOR ALL USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Public Anon Budgets Full Access" ON public.budgets;
CREATE POLICY "Public Anon Budgets Full Access" ON public.budgets
    FOR ALL USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Public Anon Categories Full Access" ON public.categories;
CREATE POLICY "Public Anon Categories Full Access" ON public.categories
    FOR ALL USING (true) WITH CHECK (true);
