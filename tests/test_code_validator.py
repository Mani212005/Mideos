"""Tests for code validator."""

import pytest
from mideos.rendering.code_validator import validate_manim_code


def test_valid_scene():
    code = '''
from manim import *
class MyScene(Scene):
    def construct(self):
        self.play(Write(Text("Hi")))
'''
    ok, msg = validate_manim_code(code)
    assert ok, msg


def test_syntax_error():
    ok, msg = validate_manim_code("class X(Sce")  # invalid
    assert not ok
    assert "Syntax" in msg


def test_no_scene_class():
    ok, msg = validate_manim_code("x = 1")
    assert not ok
    assert "Scene" in msg


def test_forbidden_open():
    code = '''
from manim import *
class S(Scene):
    def construct(self):
        open("/tmp/x")
'''
    ok, msg = validate_manim_code(code)
    assert not ok
    assert "forbidden" in msg.lower()
