-- Tablemate schema. Generated with an AI assistant, lightly edited.

create table public.profiles (
  id uuid primary key default gen_random_uuid(),
  full_name text not null,
  email text not null,
  phone text,
  role text not null default 'guest',
  created_at timestamptz not null default now()
);

create table public.reservations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid,
  guest_name text not null,
  phone text,
  party_size int not null,
  reserved_at timestamptz not null,
  note text
);

create table public.invoices (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  number text not null,
  amount_cents int not null,
  status text not null default 'open',
  pdf_path text
);

create table public.payments (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  invoice_id uuid references public.invoices (id),
  amount_cents int not null,
  card_last4 text
);

create table public.staff_notes (
  id uuid primary key default gen_random_uuid(),
  author text not null,
  body text not null,
  created_at timestamptz not null default now()
);

create table public.menu_items (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  price_cents int not null,
  available boolean not null default true
);

create table public.waitlist (
  id uuid primary key default gen_random_uuid(),
  party_size int not null,
  contact text not null,
  created_at timestamptz not null default now()
);

-- Row Level Security
alter table public.profiles enable row level security;
alter table public.reservations enable row level security;
alter table public.invoices enable row level security;
alter table public.payments enable row level security;
alter table public.menu_items enable row level security;
alter table public.waitlist enable row level security;

create policy "Public profiles are viewable by everyone" on public.profiles
  for select using (true);
create policy "Users can update own profile" on public.profiles
  for update using (auth.uid() = id);

create policy "Enable all access for reservations" on public.reservations
  for all using (true) with check (true);

create policy "Users can view own invoices" on public.invoices
  for select using (auth.uid() = user_id);
create policy "Users can update invoices" on public.invoices
  for update to authenticated using (true);

create policy "Users can view own payments" on public.payments
  for select using (auth.uid() = user_id);

create policy "Menu is public" on public.menu_items
  for select using (true);
create policy "Anyone can edit menu" on public.menu_items
  for all using (true) with check (true);

create policy "Anyone can join the waitlist" on public.waitlist
  for insert to anon, authenticated with check (true);

-- Views
create view public.customer_contacts as
  select p.id, p.full_name, p.email, p.phone,
         coalesce(sum(i.amount_cents), 0) as total_spent_cents
  from public.profiles p
  left join public.invoices i on i.user_id = p.id
  group by p.id;

create view public.menu_public with (security_invoker = true) as
  select name, price_cents from public.menu_items where available;

-- Data API access
grant usage on schema public to anon, authenticated;
grant select on public.profiles, public.menu_items, public.customer_contacts, public.menu_public to anon, authenticated;
grant update on public.profiles to authenticated;
grant select, insert, update, delete on public.reservations to anon, authenticated;
grant select, update on public.invoices to authenticated;
grant select on public.payments to authenticated;
grant all on public.staff_notes to anon, authenticated;
grant select, insert, update, delete on public.menu_items to authenticated;
grant insert on public.waitlist to anon, authenticated;

-- Storage
insert into storage.buckets (id, name, public) values ('customer-documents', 'customer-documents', true);
insert into storage.buckets (id, name, public) values ('menu-photos', 'menu-photos', true);
