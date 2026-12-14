"""Offline contract for the bundled Whisper worked example."""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest


EXAMPLE = Path(__file__).resolve().parents[1] / "skills/extras/project-showcase/assets/whisper.html"


class Example(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.words = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.words.append(data)


class WhisperExampleTests(unittest.TestCase):
    def setUp(self):
        self.html = EXAMPLE.read_text(encoding="utf-8")
        self.page = Example()
        self.page.feed(self.html)

    def test_setup_and_comparison_survive_without_styles(self):
        text = " ".join(" ".join(self.page.words).split())
        for phrase in (
            "Apple silicon", "source beta", "no public installer", "TextEdit",
            "Option + Space", "Meet me at the library at three.", "Simulated insertion",
            "Microphone", "Accessibility", "Ollama", "Archify",
            "Can you, can you explain how temporal handles retries?",
            "Can you explain how Temporal handles retries?",
        ):
            self.assertIn(phrase.casefold(), text.casefold())
        self.assertEqual(text.count("I think the timeout is 15 seconds, not 50."), 2)

    def test_modes_are_labelled_native_radios_with_one_default(self):
        radios = [attrs for tag, attrs in self.page.elements if tag == "input"]
        self.assertEqual([r["type"] for r in radios], ["radio", "radio"])
        self.assertEqual({r["name"] for r in radios}, {"mode"})
        self.assertEqual([r["id"] for r in radios if "checked" in r], ["raw"])
        labels = {attrs["for"] for tag, attrs in self.page.elements if tag == "label"}
        self.assertEqual(labels, {"raw", "smart"})
        for radio in radios:
            self.assertIn(f'#{radio["id"]}:checked', self.html)

    def test_no_remote_resources_active_content_or_broken_fragments(self):
        ids = {attrs["id"] for _, attrs in self.page.elements if "id" in attrs}
        for tag, attrs in self.page.elements:
            self.assertNotIn(tag, {"script", "iframe", "object", "embed", "form", "base", "link"})
            for key, value in attrs.items():
                self.assertFalse(key.startswith("on"))
                self.assertNotIn(key, {"src", "srcset", "poster", "data", "action"})
                if key == "href":
                    self.assertTrue(value.startswith("#"))
                    self.assertIn(value[1:], ids)
        self.assertIsNone(re.search(r"@import|url\s*\(", self.html, re.I))
