from datetime import date, timedelta
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
from render_foundry import Day
from render_factory_live import (
    public_repo, normalize_commit, validate_snapshot, project_links, replace_block,
    dashboard, terminal, adapt_foundry, START, END,
)
from render_factory_art import circuit, toolkit, research, showcase, hero

def repo(name="ItsKyz3n",**extra):
    return dict({"name":name,"full_name":"ItsKyz3n/"+name,"visibility":"public","private":False},**extra)

class FactoryTests(unittest.TestCase):
    def test_public_only(self):
        self.assertIsNotNone(public_repo(repo(),"ItsKyz3n"))
        self.assertIsNone(public_repo(repo("hidden",private=True),"ItsKyz3n"))
        self.assertIsNone(public_repo(repo("hidden",visibility="private"),"ItsKyz3n"))
        self.assertIsNone(public_repo(dict(name="uncertain",full_name="ItsKyz3n/uncertain"),"ItsKyz3n"))
        self.assertIsNone(public_repo(dict(name="other",full_name="Other/other",visibility="public"),"ItsKyz3n"))
    def test_commit_sanitization_and_refresh_filter(self):
        r=public_repo(repo(),"ItsKyz3n")
        c=dict(sha="abcdef123456",date="2026-12-30T10:00:00Z",message="Fix < & >")
        self.assertEqual(normalize_commit(c,r)["message"],"Fix < & >")
        self.assertIsNone(normalize_commit(dict(c,message="Refresh factory telemetry"),r))
        self.assertIsNone(normalize_commit(dict(c,sha="invalid!"),r))
        self.assertIsNone(normalize_commit(dict(c,author={"login":"github-actions[bot]"}),r))
    def test_snapshot_and_links(self):
        data={"as_of":"2026-12-31","repos":[repo(),repo("actual",language="Java",stargazers_count=2),repo("private",private=True)],"commits":[
            {"repo":"ItsKyz3n/actual","sha":"abcdef123","date":"2026-12-30T10:00:00Z","message":"Fix < & >"},
            {"repo":"ItsKyz3n/private","sha":"abcdef123","date":"2026-12-30T10:00:00Z","message":"private secret"},
        ]}
        snap=validate_snapshot(data,"ItsKyz3n")
        self.assertEqual(len(snap["repos"]),2)
        self.assertEqual(len(snap["commits"]),1)
        self.assertIn("https://github.com/ItsKyz3n/actual",project_links(snap,"ItsKyz3n"))
        self.assertNotIn("private",project_links(snap,"ItsKyz3n"))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"README.md";p.write_text(f"Before\n{START}\n{END}\nAfter")
            replace_block(p,snap,"ItsKyz3n");first=p.read_text()
            replace_block(p,snap,"ItsKyz3n");self.assertEqual(p.read_text(),first)
        days=[Day(date(2026,12,30)-timedelta(days=364-i),i%7,(i%7>0)) for i in range(365)]
        for svg in (dashboard(days,snap),terminal(snap)):
            ET.fromstring(svg)
            self.assertIn("prefers-color-scheme:light",svg)
            self.assertNotIn("private secret",svg)
    def test_static_svg_xml(self):
        for svg in (hero(),circuit(),toolkit(),research(),showcase()):
            ET.fromstring(svg)
            self.assertIn("prefers-reduced-motion",svg)

if __name__=="__main__":unittest.main()
