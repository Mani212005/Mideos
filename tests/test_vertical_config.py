"""Tests for vertical config."""

from mideos.rendering.vertical_config import VerticalConfig, DEFAULT_VERTICAL_CONFIG


def test_default():
    c = DEFAULT_VERTICAL_CONFIG
    assert c.pixel_width == 1080
    assert c.pixel_height == 1920
    assert c.frame_width == 9
    assert c.frame_height == 16
    assert c.fps == 60


def test_snippet():
    c = VerticalConfig(pixel_width=100, pixel_height=200)
    s = c.to_manim_config_snippet()
    assert "100" in s
    assert "200" in s
