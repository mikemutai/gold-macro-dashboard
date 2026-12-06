"""Mount the bundled oneko.js cursor companion in a Streamlit app.

Keep this file and oneko.js beside the app entrypoint. The entrypoint can use:

    from streamlit_oneko import add_oneko
    add_oneko()

Requires Streamlit 1.52 or newer. The JavaScript is trusted project code.
"""

from pathlib import Path

import streamlit as st

_oneko_component = None


def add_oneko() -> None:
    """Mount the browser-side neko cursor component."""
    global _oneko_component

    if _oneko_component is None:
        script_path = Path(__file__).with_name("oneko.js")
        if not script_path.is_file():
            raise FileNotFoundError(
                f"Could not find {script_path.name}. Keep it beside "
                "streamlit_oneko.py."
            )

        script = script_path.read_text(encoding="utf-8")
        # oneko.js starts the cat the first time it loads. On a later mount (after Streamlit
        # unmounted the component) the script is skipped because window.oneko already exists,
        # so start() is called explicitly. start() does nothing if the cat is already there.
        component_js = (
            "export default function(component) {\n"
            + script
            + "\nif (window.oneko) window.oneko.start();"
            + "\nreturn () => { if (window.oneko) window.oneko.stop(); };\n}"
        )
        _oneko_component = st.components.v2.component(
            "oneko_cursor",
            js=component_js,
        )

    _oneko_component()
