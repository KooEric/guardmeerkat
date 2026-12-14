"""Tests for prove.py.

The local-only guard and the report logic run everywhere. The end-to-end test needs a PostgreSQL
server you can throw databases at: set GM_TEST_DB_URL (CI runs one), for example
  GM_TEST_DB_URL=postgresql://postgres:postgres@127.0.0.1:54322/postgres python3 -m unittest tests.test_prove
It replays examples/tablemate's migrations on plain PostgreSQL with the Supabase roles from
tests/fixtures/supabase-roles.sql, proves its holes, checks that nothing was changed, then applies
examples/tablemate-fix and checks that nothing is left to prove.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from urllib.parse import urlparse, urlunparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PROVE = os.path.join(ROOT, "skills", "guardmeerkat", "scripts", "prove.py")
DEMO = os.path.join(ROOT, "examples", "tablemate")
sys.path.insert(0, os.path.join(ROOT, "skills", "guardmeerkat", "scripts"))
import prove  # noqa: E402


class LocalOnlyTests(unittest.TestCase):
    def test_only_this_computer(self):
        for url in ("postgresql://postgres:postgres@127.0.0.1:54322/postgres", "postgres://u@localhost/db",
                    "postgresql://u@[::1]:5432/db", "postgresql:///db?host=/var/run/postgresql"):
            self.assertTrue(prove.is_local(url), url)
        for url in ("postgresql://postgres:pw@db.abcdefghijklmnop.supabase.co:5432/postgres",
                    "postgresql://u@10.0.0.5/db", "postgresql://u@127.0.0.1.example.com/db", "mysql://u@127.0.0.1/db",
                    "postgresql://u@aws-0-eu-central-1.pooler.supabase.com:6543/postgres"):
            self.assertFalse(prove.is_local(url), url)

    def test_remote_database_is_refused_before_anything_runs(self):
        p = subprocess.run([sys.executable, "-I", PROVE, "--db-url", "postgresql://postgres:pw@db.example.supabase.co:5432/postgres"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 2)
        self.assertIn("only runs against a database on this computer", p.stderr)


class ReportTests(unittest.TestCase):
    def rows(self, table, columns, tries, rows=3):
        out = [{"kind": "meta", "user": "postgres", "triggers_off": True, "anon": True, "authenticated": True, "can_be_anon": True},
               {"kind": "table", "schema": "public", "table": table, "view": False, "rls": True, "rows": rows,
                "seeded": False, "columns": columns}]
        for actor, action, status, extra in tries:
            out.append(dict({"kind": "try", "schema": "public", "table": table, "actor": actor, "action": action, "status": status}, **extra))
        return out

    def test_public_menu_read_is_a_note_but_profiles_read_is_high(self):
        menu = prove.verdicts(self.rows("menu_items", ["id", "name", "price_cents"], [("anon", "read", "ok", {"rows": 3})]))
        self.assertEqual(menu["public.menu_items"]["severity"], "low")
        people = prove.verdicts(self.rows("profiles", ["id", "email"], [("anon", "read", "ok", {"rows": 3})]))
        self.assertEqual(people["public.profiles"]["severity"], "high")

    def test_writes_and_errors(self):
        t = prove.verdicts(self.rows("notes", ["id", "body"], [
            ("anon", "delete", "ok", {"rows": 3}),
            ("anon", "insert", "error", {"code": "42501", "message": "new row violates row-level security policy for table \"notes\""}),
            ("stranger", "update", "error", {"code": "42501", "message": "permission denied for table notes"}),
            ("stranger", "insert", "error", {"code": "23502", "message": "null value in column"}),
        ]))["public.notes"]
        self.assertEqual(t["severity"], "critical")
        self.assertEqual(t["proven"], [("anon", "delete")])
        self.assertEqual(t["anon"]["insert"], {"blocked": "row level security"})
        self.assertEqual(t["stranger"]["update"], {"blocked": "not granted"})
        self.assertIn("untested", t["stranger"]["insert"])

    def test_owner_changing_their_role_is_high(self):
        t = prove.verdicts(self.rows("profiles", ["id", "role"], [("owner", "own:role", "ok", {"rows": 1, "to": "staff"})]))["public.profiles"]
        self.assertEqual(t["severity"], "high")
        self.assertIn("`role`", prove.headline(t))


@unittest.skipUnless(os.environ.get("GM_TEST_DB_URL") and shutil.which("psql"), "set GM_TEST_DB_URL to a throwaway PostgreSQL server")
class EndToEndTests(unittest.TestCase):
    def setUp(self):
        base = urlparse(os.environ["GM_TEST_DB_URL"])
        self.admin = urlunparse(base)
        self.name = "gm_prove_" + uuid.uuid4().hex[:8]
        self.url = urlunparse(base._replace(path="/" + self.name))
        self.psql(self.admin, "-c", f"create database {self.name}")
        for f in ("tests/fixtures/supabase-roles.sql", "examples/tablemate/supabase/migrations/001_init.sql",
                  "examples/tablemate/supabase/migrations/002_menu_staff_only.sql", "examples/tablemate/supabase/seed.sql"):
            self.psql(self.url, "-f", os.path.join(ROOT, f))
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        self.psql(self.admin, "-c", f"drop database if exists {self.name}")
        shutil.rmtree(self.tmp, ignore_errors=True)

    def psql(self, url, *args):
        return subprocess.run(["psql", url, "-X", "-q", "-A", "-t", "-v", "ON_ERROR_STOP=1", *args],
                              check=True, capture_output=True, text=True).stdout

    def snapshot(self):
        return self.psql(self.url, "-c", "select (select count(*) from public.reservations), (select count(*) from public.staff_notes), "
                                         "(select string_agg(role, ',' order by id) from public.profiles), "
                                         "(select string_agg(status || amount_cents, ',' order by id) from public.invoices)")

    def prove(self, *args):
        out = os.path.join(self.tmp, "proof.json")
        p = subprocess.run([sys.executable, "-I", PROVE, DEMO, "--db-url", self.url, "--json", out, *args], capture_output=True, text=True)
        with open(out) as fh:
            return p, json.load(fh)

    def test_proves_the_planted_holes_changes_nothing_and_clears_after_the_fix(self):
        before = self.snapshot()
        p, report = self.prove()
        self.assertEqual(p.returncode, 1, p.stderr)
        self.assertEqual(self.snapshot(), before, "prove must leave every row as it was")
        sev = {t["table"]: t["severity"] for t in report["tables"]}
        proven = {(t["table"], a, b) for t in report["tables"] for a, b in t["proven"]}
        # V1, V3: anyone rewrites bookings and staff notes; V4: the view leaks contacts; V2: profiles readable
        self.assertEqual(sev["reservations"], "critical")
        self.assertEqual(sev["staff_notes"], "critical")
        self.assertEqual(sev["customer_contacts"], "high")
        self.assertIn(("profiles", "anon", "read"), proven)
        # V13: a guest sets their own invoice's status; V14: a guest makes themselves staff
        self.assertIn(("invoices", "owner", "own:status"), proven)
        self.assertIn(("profiles", "owner", "own:role"), proven)
        # look-alikes D1, D2, D3, D4 stay quiet or are notes
        self.assertEqual(sev["payments"], "")
        for table in ("menu_items", "menu_public", "waitlist"):
            self.assertEqual(sev[table], "low", table)
        self.assertIn("confirms PF005", p.stdout)

        self.psql(self.url, "-f", os.path.join(ROOT, "examples/tablemate-fix/supabase/migrations/003_lock_down.sql"))
        first = os.path.join(self.tmp, "before.json")
        with open(first, "w") as fh:
            json.dump(report, fh)
        p, after = self.prove("--baseline", first)
        self.assertEqual(p.returncode, 0, p.stdout)
        self.assertEqual(after["compare"]["remaining"], [])
        self.assertEqual(after["compare"]["new"], [])
        self.assertIn("NOTHING PROVEN", p.stdout)


if __name__ == "__main__":
    unittest.main()
