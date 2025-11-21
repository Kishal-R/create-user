-- Supabase table schemas (run these in Supabase SQL editor)

-- users table
create table if not exists public.users (
  id uuid primary key default gen_random_uuid(),
  email text unique not null,
  username text not null,
  password_hash text not null,
  is_verified boolean default false,
  created_at timestamptz default now()
);

-- email_otps table
create table if not exists public.email_otps (
  id uuid primary key default gen_random_uuid(),
  email text not null,
  otp_hash text not null,
  expires_at timestamptz not null,
  created_at timestamptz default now()
);

-- Add RLS policies as needed; ensure your service role key is used server-side for writes.
