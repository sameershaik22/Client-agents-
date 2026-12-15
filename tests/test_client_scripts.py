"""Unit and repository-integrity tests for Client Machine scripts and assets."""

import csv
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
JAANCH_PATH = ROOT / ".claude" / "client" / "jaanch.py"
MEET_PATH = ROOT / ".claude" / "client" / "meet.py"


def load_module(name: str, path: Path):
    """Load a Python module directly from a file path."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestJaanch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jaanch = load_module("jaanch", JAANCH_PATH)

    def test_check_complete_site_has_no_gaps(self):
        html = """<!doctype html>
        <html>
          <head>
            <title>Bright Smile Dental Clinic Kondapur</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <meta name="description" content="Trusted family dental clinic in Kondapur offering implants and braces.">
          </head>
          <body>
            <a href="https://wa.me/919000011101">WhatsApp</a>
            <a href="/book">Book an appointment</a>
            <iframe src="https://maps.google.com/maps?q=Kondapur"></iframe>
            <section>Patient Testimonials &amp; Reviews</section>
            <form><input name="phone" type="tel"></form>
            <footer>&copy; 2026 Bright Smile Dental</footer>
          </body>
        </html>"""
        flags, gaps = self.jaanch.check(html, "https://brightsmile.example", 0.5, 2026)
        self.assertTrue(flags["https"])
        self.assertTrue(flags["mobile_ready"])
        self.assertTrue(flags["whatsapp_button"])
        self.assertTrue(flags["booking"])
        self.assertTrue(flags["maps"])
        self.assertTrue(flags["reviews"])
        self.assertTrue(flags["meta_description"])
        self.assertTrue(flags["contact_form"])
        self.assertEqual(flags["copyright_year"], 2026)
        self.assertEqual(gaps, [])

    def test_check_missing_elements_and_old_year(self):
        html = """<html><head><title>Old Clinic</title></head>
        <body><p>Welcome</p><footer>&copy; 2020 Old Clinic</footer></body></html>"""
        _, gaps = self.jaanch.check(html, "http://oldclinic.example", 8.2, 2026)
        for expected in (
            "no_https",
            "slow",
            "not_mobile",
            "no_whatsapp",
            "no_booking",
            "no_maps",
            "no_reviews",
            "no_meta",
            "old_year",
            "no_contact_form",
        ):
            self.assertIn(expected, gaps)

    def test_audit_pipeline_scores_and_writes_sorted_csv(self):
        sample_html = (
            "<!doctype html><html><head><title>Local Dental Studio</title>"
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">'
            "</head><body><h1>Local Dental Studio</h1>"
            "<p>Family dental clinic offering checkups, root canal, implants, and aligners in Kondapur.</p>"
            "<footer>&copy; 2026 Local Dental Studio</footer></body></html>"
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            leads_csv = tmp_path / "leads.csv"
            leads_csv.write_text(
                "name,area,city,website,contact_page,source_url,phone_public,what_they_do\n"
                "Local Studio,Kondapur,Hyderabad,https://localstudio.example,,,9000011101,Dental care\n"
                "No Site Clinic,Kondapur,Hyderabad,none,,,9000011102,Dental care\n",
                encoding="utf-8",
            )
            out_dir = tmp_path / "out"
            with (
                mock.patch.object(
                    self.jaanch,
                    "fetch",
                    return_value=(200, "https://localstudio.example", 0.4, sample_html, ""),
                ),
                mock.patch.object(
                    sys,
                    "argv",
                    [
                        "jaanch.py",
                        "audit",
                        str(leads_csv),
                        "--out",
                        str(out_dir),
                        "--asof",
                        "2026-12-15",
                    ],
                ),
            ):
                self.jaanch.main()

            audit_csv = out_dir / "audit.csv"
            self.assertTrue(audit_csv.exists())
            with audit_csv.open(encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 2)
            by_name = {r["name"]: r for r in rows}
            self.assertEqual(by_name["Local Studio"]["site_up"], "yes")
            self.assertEqual(by_name["Local Studio"]["https"], "yes")
            self.assertEqual(by_name["Local Studio"]["mobile_ready"], "yes")
            self.assertEqual(by_name["No Site Clinic"]["site_up"], "no")
            self.assertEqual(by_name["No Site Clinic"]["gaps"], "no_website")
            scores = [int(r["opportunity"]) for r in rows]
            self.assertEqual(scores, sorted(scores, reverse=True))

    def test_cli_audit_no_website_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            leads_csv = tmp_path / "leads.csv"
            leads_csv.write_text(
                "name,area,city,website,contact_page,source_url,phone_public,what_they_do\n"
                "No Site Clinic,Kondapur,Hyderabad,none,,,9000011102,Dental care\n",
                encoding="utf-8",
            )
            out_dir = tmp_path / "out"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(JAANCH_PATH),
                    "audit",
                    str(leads_csv),
                    "--out",
                    str(out_dir),
                    "--asof",
                    "2026-12-15",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            with (out_dir / "audit.csv").open(encoding="utf-8") as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["gaps"], "no_website")
            self.assertEqual(rows[0]["opportunity"], "6")


class TestMeet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meet = load_module("meet", MEET_PATH)

    def test_gcal_link_builds_template_url(self):
        url = self.meet.gcal_link(
            "2026-12-16T05:30:00.000Z", 15, "Smile Dental x Studio", "WhatsApp gap"
        )
        self.assertTrue(url.startswith("https://calendar.google.com/calendar/render?"))
        self.assertIn("action=TEMPLATE", url)
        self.assertIn("20261216T053000Z%2F20261216T054500Z", url)

    def test_cli_link_command(self):
        proc = subprocess.run(
            [
                sys.executable,
                str(MEET_PATH),
                "link",
                "--start",
                "2026-12-16T05:30:00.000Z",
                "--title",
                "Test Clinic x Studio",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertIn("calendar_link", payload)

    def test_cli_free_reports_not_set_up_without_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean_env = {
                k: v
                for k, v in os.environ.items()
                if k not in ("MEET_BOOKER_URL", "MEET_BOOKER_SECRET")
            }
            proc = subprocess.run(
                [sys.executable, str(MEET_PATH), "free"],
                cwd=tmp,
                env=clean_env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload.get("error"), "not_set_up")


class TestRepoIntegrity(unittest.TestCase):
    def test_json_configs_are_valid(self):
        for rel in (".claude/settings.json", ".mcp.json", "n8n/Client_Machine.json"):
            with self.subTest(file=rel):
                data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
                self.assertIsInstance(data, dict)

    def test_agents_and_command_have_frontmatter(self):
        files = [
            ROOT / ".claude" / "commands" / "client.md",
            *[
                ROOT / ".claude" / "agents" / f"{name}.md"
                for name in ("khoji", "jaanch", "dastak", "peecha", "milan", "hisaab")
            ],
        ]
        for path in files:
            with self.subTest(file=path.name):
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("---\n") or text.startswith("---\r\n"))
                self.assertIn("description:", text)

    def test_profiles_have_required_fields(self):
        for rel in ("samples/profile.txt", "profile.txt"):
            with self.subTest(file=rel):
                text = (ROOT / rel).read_text(encoding="utf-8")
                for key in ("name:", "studio:", "services:", "booking_link:"):
                    self.assertIn(key, text)

    def test_sample_csv_schemas(self):
        expected = {
            "leads.csv": {"name", "area", "website", "what_they_do"},
            "audit.csv": {"name", "site_up", "gaps", "gap_text", "opportunity"},
            "pitches.csv": {"name", "gap_used", "whatsapp", "email_subject", "email_body"},
            "followup_plan.csv": {"date", "business", "step", "channel", "message"},
        }
        base = ROOT / "samples" / "example-output"
        for filename, required_cols in expected.items():
            with self.subTest(file=filename):
                with (base / filename).open(encoding="utf-8-sig") as fh:
                    reader = csv.DictReader(fh)
                    self.assertTrue(required_cols.issubset(set(reader.fieldnames or [])))
                    self.assertGreater(len(list(reader)), 0)


if __name__ == "__main__":
    unittest.main()
