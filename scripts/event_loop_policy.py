# If needed, ensure Windows event loop policy works with Streamlit on Python 3.8+
# Not used by default; provided for manual activation.
import asyncio, sys

if sys.platform.startswith('win'):
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        pass

