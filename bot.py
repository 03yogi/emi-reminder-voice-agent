"""Start the voice agent for a browser call.

    .venv/bin/python bot.py                        call Rahul Sharma (LF-1003)
    BORROWER_ID=LF-1004 .venv/bin/python bot.py    call another borrower

Then open http://localhost:7860/client in a browser, click Connect, and
allow the microphone. Asha speaks first. Use headphones, so she does not
hear her own voice.

Keys needed in .env: GEMINI_API_KEY, DEEPGRAM_API_KEY, ELEVENLABS_API_KEY.
All tuning values are in config.py, under "Voice layer".
"""

from dotenv import load_dotenv
from pipecat.runner.types import RunnerArguments
from pipecat.runner.utils import create_transport
from pipecat.transports.base_transport import TransportParams

import config
from voice.call import run_call

load_dotenv(config.ROOT / ".env")

# One entry per way of connecting. We use the local browser call only.
# For real telephony, a provider's transport would be added here. Nothing else changes.
TRANSPORTS = {
    "webrtc": lambda: TransportParams(audio_in_enabled=True, audio_out_enabled=True),
}


async def bot(runner_args: RunnerArguments):
    """Pipecat's runner calls this once for each browser connection."""
    transport = await create_transport(runner_args, TRANSPORTS)
    await run_call(transport, runner_args)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()
