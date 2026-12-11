-- Only staff may change the menu.
drop policy "Anyone can edit menu" on public.menu_items;

create policy "Staff can edit menu" on public.menu_items
  for all to authenticated
  using (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'staff'))
  with check (exists (select 1 from public.profiles p where p.id = auth.uid() and p.role = 'staff'));
