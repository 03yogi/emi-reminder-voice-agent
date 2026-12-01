"""Reply latency for the turns Pipecat's own observer cannot measure.

Pipecat's UserBotLatencyObserver starts its clock when the VAD says the caller
stopped speaking. A very short answer, such as "Yes" or "Why?", can be shorter
than VAD_START_SECONDS. Then the VAD never fires, the turn starts from the
transcript instead, and the observer has no start point. That turn gets no number.

This observer fills the gap. For those turns only, it measures from the final
transcript to the first agent audio. That number leaves out the endpointing
wait and the STT time, so it is smaller than the true latency. The call log
keeps the two kinds of number in separate lists, and the report must not mix them.
"""

import time

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    TranscriptionFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed
from pipecat.processors.frame_processor import FrameDirection


class TranscriptLatencyObserver(BaseObserver):
    """Emits on_transcript_latency(observer, seconds) for turns with no VAD stop."""

    def __init__(self, **kwargs):
        super().__init__(observe_every_push=False, **kwargs)
        self._vad_stopped = False               # Pipecat's observer covers this turn
        self._transcript_at: float | None = None
        self.last_language: str | None = None    # the language tag the STT put on its last transcript
        self._register_event_handler("on_transcript_latency")

    async def on_push_frame(self, data: FramePushed):
        if data.direction != FrameDirection.DOWNSTREAM:
            return
        frame = data.frame
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self._vad_stopped = False
            self._transcript_at = None
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            self._vad_stopped = True
        elif isinstance(frame, TranscriptionFrame):
            self._transcript_at = time.time()   # a later final transcript replaces an earlier one
            self.last_language = str(frame.language) if frame.language else None
        elif isinstance(frame, BotStartedSpeakingFrame):
            if not self._vad_stopped and self._transcript_at is not None:
                await self._call_event_handler("on_transcript_latency", time.time() - self._transcript_at)
            self._vad_stopped = False
            self._transcript_at = None
