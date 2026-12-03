"""Run the bundled oneko.js cursor companion in a Streamlit app.

Commit this file alongside oneko.js. In your Streamlit app, add:

    from streamlit_oneko import add_oneko
    add_oneko()

Requires a Streamlit version whose st.html supports
unsafe_allow_javascript=True. Only use this with trusted JavaScript.
"""

from pathlib import Path

import streamlit as st


def add_oneko() -> None:
    """Load oneko.js from this module's directory into the Streamlit page."""
    script_path = Path(__file__).with_name("oneko.js")
    if not script_path.is_file():
        raise FileNotFoundError(
            f"Could not find {script_path.name}. Keep oneko.js beside "
            "streamlit_oneko.py."
        )

    script = script_path.read_text(encoding="utf-8")
    st.html(f"<script>\n{script}\n</script>", unsafe_allow_javascript=True)
