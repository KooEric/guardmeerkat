-- Made-up people. No real names, emails or phone numbers.
insert into public.profiles (id, full_name, email, phone, role) values
  ('00000000-0000-4000-8000-000000000001', 'Mina Okafor', 'mina@example.com', '555-0101', 'guest'),
  ('00000000-0000-4000-8000-000000000002', 'Jonas Whitfield', 'jonas@example.com', '555-0102', 'guest'),
  ('00000000-0000-4000-8000-000000000003', 'Priya Lindqvist', 'priya@example.com', '555-0103', 'staff');

insert into public.reservations (user_id, guest_name, phone, party_size, reserved_at, note) values
  ('00000000-0000-4000-8000-000000000001', 'Mina Okafor', '555-0101', 2, now() + interval '1 day', 'window table'),
  ('00000000-0000-4000-8000-000000000002', 'Jonas Whitfield', '555-0102', 6, now() + interval '2 days', 'birthday');

insert into public.invoices (id, user_id, number, amount_cents, status, pdf_path) values
  ('00000000-0000-4000-8000-0000000000a1', '00000000-0000-4000-8000-000000000001', 'INV-1001', 8400, 'paid', 'invoices/INV-1001.pdf'),
  ('00000000-0000-4000-8000-0000000000a2', '00000000-0000-4000-8000-000000000002', 'INV-1002', 23150, 'open', 'invoices/INV-1002.pdf');

insert into public.payments (user_id, invoice_id, amount_cents, card_last4) values
  ('00000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-0000000000a1', 8400, '0000');

insert into public.staff_notes (author, body) values
  ('Priya', 'Table 4 guest disputes the last bill, do not seat without manager.'),
  ('Priya', 'Alarm code changes on Monday.');

insert into public.menu_items (name, price_cents) values ('Mushroom risotto', 1800), ('Lemon tart', 900);
insert into public.waitlist (party_size, contact) values (4, '555-0144');
