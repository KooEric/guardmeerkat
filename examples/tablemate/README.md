# Tablemate (deliberately leaky demo app)

A small restaurant-booking app of the kind an AI coding tool produces in an afternoon: Vite,
React and Supabase, with guests, reservations, invoices, staff notes and a menu.

**It is broken on purpose.** Thirteen realistic security holes are planted in it, next to ten
look-alikes that are fine. [`ANSWERS.md`](ANSWERS.md) lists every one, so guardmeerkat (or any
other tool) can be scored against a known answer instead of an opinion.

Do not deploy this with real data. All names, emails and phone numbers in the seed are made up.

```bash
python3 ../../skills/guardmeerkat/scripts/scan.py . --json before.json     # expect NO-GO
cp -r ../tablemate-fix/. . && git rm --cached .env                         # apply the fixes
python3 ../../skills/guardmeerkat/scripts/scan.py . --baseline before.json # expect GO, nothing new
```

To try the live check, create an empty Supabase project, run `supabase/migrations/*.sql` and
`supabase/seed.sql` in its SQL editor, and point `liveprobe.py` at it. Use a throwaway project.
