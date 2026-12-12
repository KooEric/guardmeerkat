-- Closes the database holes listed in ../tablemate/ANSWERS.md. A new migration: applied ones are never edited.

-- V1: reservations belong to the guest who made them
drop policy "Enable all access for reservations" on public.reservations;
create policy "Guests manage own reservations" on public.reservations
  for all to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
revoke all on public.reservations from anon;

-- V2: a profile is visible to its owner only
drop policy "Public profiles are viewable by everyone" on public.profiles;
create policy "Users can view own profile" on public.profiles
  for select to authenticated using (auth.uid() = id);
revoke select on public.profiles from anon;

-- V3: staff notes get RLS and a staff-only policy
alter table public.staff_notes enable row level security;
revoke all on public.staff_notes from anon, authenticated;
grant select, insert on public.staff_notes to authenticated;
create policy "Staff read and write notes" on public.staff_notes
  for all to authenticated
  using (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'staff'))
  with check (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'staff'));

-- V4: the view obeys the tables' policies, and guests cannot query it
alter view public.customer_contacts set (security_invoker = true);
revoke select on public.customer_contacts from anon;

-- V5: invoices and ID scans are served through signed URLs only
update storage.buckets set public = false where id = 'customer-documents';

-- V14: a guest may edit their name and phone, never their role
revoke update on public.profiles from authenticated;
grant update (full_name, phone) on public.profiles to authenticated;

-- V13: only the server marks invoices as paid
drop policy "Users can update invoices" on public.invoices;
revoke update on public.invoices from authenticated;
