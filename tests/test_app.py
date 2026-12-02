import gradio as gr

import app


def test_gradio_app_builds_without_starting_server():
    assert isinstance(app.demo, gr.Blocks)
    assert app.demo.title == "SemanticMotion Digital Twin"
