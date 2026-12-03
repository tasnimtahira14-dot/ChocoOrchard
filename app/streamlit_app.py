"""ChocoOrchard storefront: page setup, theme, top navigation and footer.

The root `streamlit_app.py` (what Streamlit Community Cloud runs) calls `main()`.
This file can also be run directly: `streamlit run app/streamlit_app.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

# When Streamlit runs THIS file directly, only app/ is on the import path, so
# `import app...` would fail. Add the project root first.
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st  # noqa: E402 - must come after the path fix above

from app.components.states import footer  # noqa: E402
from app.components.theme import apply_theme  # noqa: E402
from app.routes import pages  # noqa: E402
from app.services import cart  # noqa: E402


def main() -> None:
    # Must be the first Streamlit call of every run.
    st.set_page_config(
        page_title="ChocoOrchard — fruit-shaped chocolates",
        page_icon=":material/nutrition:",
        layout="wide",
    )
    apply_theme()

    # The cart count is read on every run. Cart buttons use callbacks, which run
    # before this line, so "Cart (n)" is always up to date (US-10 AC1).
    app_pages = pages(cart_count=cart.item_count())
    # Top navigation (doc 02 §5.2). Checkout and the confirmation page are hidden
    # from the menu. Passport and Owner pages join this list as they are built.
    current = st.navigation(app_pages.all(), position="top")
    current.run()
    footer()


if __name__ == "__main__":
    main()
