import gradio as gr

import app


def test_gradio_app_builds_without_starting_server():
    assert isinstance(app.demo, gr.Blocks)
    assert app.demo.title == "SemanticMotion Digital Twin"


def test_zerogpu_runtime_handler_is_registered_callable():
    assert callable(app.zerogpu_runtime_check)
    message = app.zerogpu_runtime_check()
    assert "simulation-only" in message
