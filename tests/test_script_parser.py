"""Tests for script parser."""

import pytest
from mideos.core.script_parser import ScriptParser, parse_script, ParsedScript, Scene


def test_parse_empty():
    assert parse_script("").scenes == []
    assert parse_script("   ").scenes == []


def test_parse_single_sentence():
    r = parse_script("Hello world.")
    assert len(r.scenes) == 1
    assert r.scenes[0].text == "Hello world."
    assert r.scenes[0].scene_id == 1
    assert r.scenes[0].estimated_duration >= 0.5


def test_parse_multiple_sentences():
    r = parse_script("First sentence. Second sentence. Third.")
    assert len(r.scenes) >= 2
    assert r.scenes[0].text == "First sentence."
    assert r.scenes[1].text == "Second sentence."


def test_parse_scene_break():
    r = ScriptParser(scene_break="---").parse("Scene one. More. --- Scene two.")
    assert len(r.scenes) >= 2
    texts = [s.text for s in r.scenes]
    assert "Scene two." in texts or any("Scene two" in t for t in texts)


def test_to_dict():
    r = ParsedScript(scenes=[Scene(scene_id=1, text="Hi", estimated_duration=1.0)])
    d = r.to_dict()
    assert d["scenes"][0]["text"] == "Hi"
