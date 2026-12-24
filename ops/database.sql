\set ON_ERROR_STOP on
BEGIN;
CREATE TABLE IF NOT EXISTS public.products (
  sku text PRIMARY KEY, price_cents integer NOT NULL CHECK (price_cents>0)
);
INSERT INTO public.products VALUES (:'sku', :'cents'::int)
ON CONFLICT (sku) DO UPDATE SET price_cents=excluded.price_cents;
GRANT SELECT ON public.products TO catalog, exam;
GRANT TEMPORARY ON DATABASE shop TO exam;
COMMIT;
