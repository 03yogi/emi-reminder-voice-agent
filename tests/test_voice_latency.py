"""The short-answer latency observer: measures only the turns the VAD missed."""

import unittest
from types import SimpleNamespace

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    TranscriptionFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.processors.frame_processor import FrameDirection

from voice.latency import TranscriptLatencyObserver


def pushed(frame):
    return SimpleNamespace(frame=frame, direction=FrameDirection.DOWNSTREAM)


class TranscriptLatencyTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.observer = TranscriptLatencyObserver()
        self.seen = []

        @self.observer.event_handler("on_transcript_latency")
        async def on_latency(observer, seconds):
            self.seen.append(seconds)

    async def feed(self, *frames):
        for frame in frames:
            await self.observer.on_push_frame(pushed(frame))
        import asyncio
        await asyncio.sleep(0.05)       # event handlers run as tasks

    async def test_short_answer_without_vad_is_measured(self):
        await self.feed(TranscriptionFrame("Yes.", "caller", "now"), BotStartedSpeakingFrame())
        self.assertEqual(len(self.seen), 1)
        self.assertGreaterEqual(self.seen[0], 0)

    async def test_turn_with_vad_stop_is_left_to_pipecat(self):
        await self.feed(
            VADUserStartedSpeakingFrame(),
            VADUserStoppedSpeakingFrame(),
            TranscriptionFrame("My date of birth is fifth March.", "caller", "now"),
            BotStartedSpeakingFrame(),
        )
        self.assertEqual(self.seen, [])

    async def test_agent_speech_with_no_caller_turn_is_not_measured(self):
        await self.feed(BotStartedSpeakingFrame())
        self.assertEqual(self.seen, [])

    async def test_one_measurement_per_turn(self):
        await self.feed(
            TranscriptionFrame("Yes.", "caller", "now"),
            BotStartedSpeakingFrame(),      # the filler
            BotStartedSpeakingFrame(),      # the answer after the tool
        )
        self.assertEqual(len(self.seen), 1)


class UnclaimedTextTest(unittest.IsolatedAsyncioTestCase):
    """Words the STT confirmed, which a caller turn then failed to carry. Seen live on 2026-12-01."""

    async def asyncSetUp(self):
        self.observer = TranscriptLatencyObserver()

    async def feed(self, *frames):
        for frame in frames:
            await self.observer.on_push_frame(pushed(frame))

    async def test_words_of_an_empty_turn_can_be_taken_once(self):
        await self.feed(TranscriptionFrame("Maybe next week.", "caller", "now"))
        self.assertEqual(self.observer.take_unclaimed_text(), "Maybe next week.")
        self.assertEqual(self.observer.take_unclaimed_text(), "")

    async def test_a_normal_turn_claims_its_words(self):
        await self.feed(TranscriptionFrame("I will pay on Friday.", "caller", "now"))
        self.observer.claim_text()
        self.assertEqual(self.observer.take_unclaimed_text(), "")

    async def test_the_same_frame_seen_at_each_pipeline_step_counts_once(self):
        frame = TranscriptionFrame("Yes.", "caller", "now")
        await self.feed(frame, frame, frame)
        self.assertEqual(self.observer.take_unclaimed_text(), "Yes.")

    async def test_old_words_are_not_brought_back(self):
        await self.feed(TranscriptionFrame("Hello?", "caller", "now"))
        self.assertEqual(self.observer.take_unclaimed_text(max_age_seconds=-1), "")


if __name__ == "__main__":
    unittest.main()
