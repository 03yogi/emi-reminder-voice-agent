"""One voice call: the Pipecat pipeline, connected to our agent.

The pipeline:

    browser mic -> STT -> user aggregator -> LLM -> TTS -> browser speaker -> assistant aggregator

Pipecat handles audio, turn-taking, barge-in and streaming.
Our agent supplies four things, and none of them import Pipecat:
    1. the system prompt        agents/emi_reminder/prompt.py
    2. the three tools          agents/emi_reminder/tools.py and session.py
    3. the opening instruction  opening_cue()
    4. the end-of-call action   end_call, and the wrap-up turn on a hang-up
"""

import asyncio
import os
from dataclasses import dataclass, field
from datetime import datetime

from loguru import logger
from pipecat.adapters.llm.schemas.function_schema import FunctionSchema
from pipecat.adapters.llm.schemas.tools_schema import ToolsSchema
from pipecat.audio.turn.smart_turn.local_smart_turn_v3 import LocalSmartTurnAnalyzerV3
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.audio.vad.vad_analyzer import VADParams
from pipecat.frames.frames import (
    EndFrame,
    LLMContextFrame,
    LLMMessagesAppendFrame,
    LLMRunFrame,
    TTSSpeakFrame,
)
from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import WorkerRunner
from pipecat.pipeline.worker import PipelineParams, PipelineWorker
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.processors.aggregators.llm_response_universal import (
    LLMContextAggregatorPair,
    LLMUserAggregatorParams,
)
from pipecat.services.llm_service import FunctionCallParams
from pipecat.turns.user_start import MinWordsUserTurnStartStrategy
from pipecat.turns.user_stop import SpeechTimeoutUserTurnStopStrategy, TurnAnalyzerUserTurnStopStrategy
from pipecat.turns.user_turn_strategies import UserTurnStrategies

import config
from agents.emi_reminder.borrowers import get_borrower
from agents.emi_reminder.loop import (
    LINE_DID_NOT_CATCH,
    LINE_GOODBYE,
    LINE_TECHNICAL_CLOSE,
    opening_cue,
    record_after_hangup,
)
from agents.emi_reminder.prompt import build_system_prompt
from agents.emi_reminder.session import CallSession
from agents.emi_reminder.tools import TOOLS
from call_log import save_call
from voice.latency import TranscriptLatencyObserver
from voice.services import make_llm, make_stt, make_tts

SILENCE_CHECK_CUE = "[The caller has been silent for several seconds. Ask once, briefly, if they can hear you.]"
SILENCE_CLOSE_CUE = (
    "[The caller is still silent. Say one short goodbye line, and call end_call with outcome no_response.]"
)
# Each cue also carries the session's language line, so a cue never lets the language drift.


@dataclass
class VoiceCallLog:
    """What happened on the call, in the same shape the text mode uses."""

    session: CallSession
    transcript: list[dict] = field(default_factory=list)
    latencies: list[float] = field(default_factory=list)   # seconds, caller stopped -> agent audio started
    breakdowns: list[str] = field(default_factory=list)    # where that time went, per turn
    # Short answers the VAD missed: final transcript -> agent audio started. A smaller, partial number.
    transcript_latencies: list[float] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def _text_of(message) -> str:
    """Pull the spoken text out of a context message, whatever shape it has."""
    content = message.get("content") if isinstance(message, dict) else getattr(message, "content", message)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(p.get("text", "") for p in content if isinstance(p, dict)).strip()
    return str(content or "")


class LanguageHint(FrameProcessor):
    """Sits just before the LLM. Adds the session's language hint to the caller's newest turn.

    Text mode does the same thing in loop.py. Our own cues start with "[" and get no hint.
    """

    def __init__(self, session: CallSession, **kwargs):
        super().__init__(**kwargs)
        self._session = session

    async def process_frame(self, frame, direction: FrameDirection):
        await super().process_frame(frame, direction)
        if isinstance(frame, LLMContextFrame):
            messages = frame.context.messages
            last = messages[-1] if messages else None
            if isinstance(last, dict) and last.get("role") == "user" and isinstance(last.get("content"), str):
                text = last["content"]
                if not text.startswith("[") and not text.rstrip().endswith("]"):     # not one of our cues
                    hint = self._session.language_hint(text)
                    if hint:
                        last["content"] = f"{text}\n{hint}"
        await self.push_frame(frame, direction)


def _turn_strategies() -> UserTurnStrategies | None:
    """How a caller's turn starts (barge-in) and how it ends (endpointing)."""
    start = None
    if config.BARGE_IN_MIN_WORDS > 0:
        # Ignore "haan", "okay" and other one-word listening sounds.
        start = [MinWordsUserTurnStartStrategy(min_words=config.BARGE_IN_MIN_WORDS)]
    if config.ENDPOINTING_MODE == "timer":
        stop = [SpeechTimeoutUserTurnStopStrategy(user_speech_timeout=config.ENDPOINT_SILENCE_SECONDS)]
    else:
        # A small model that reads the words and tone to judge if the caller has finished.
        stop = [TurnAnalyzerUserTurnStopStrategy(turn_analyzer=LocalSmartTurnAnalyzerV3())]
    return UserTurnStrategies(start=start, stop=stop)


async def run_call(transport, runner_args) -> None:
    borrower = get_borrower(os.getenv("BORROWER_ID", config.DEFAULT_BORROWER_ID))
    session = CallSession(borrower, hindi_script=config.HINDI_SCRIPT_IN_VOICE)
    log = VoiceCallLog(session)
    started_at = datetime.now()
    state = {"silence_prompts": 0, "saved": False, "agent_turns": 0, "llm_errors": 0, "closing": False}

    def at() -> float:
        """Seconds since the call started. Each transcript entry is stamped when its turn ends."""
        return round((datetime.now() - started_at).total_seconds(), 1)

    logger.info(f"Calling {borrower.name} ({borrower.borrower_id}). Date of birth for testing: {borrower.dob}")

    # ---- the three vendor services -----------------------------------------
    stt = make_stt()
    tts = make_tts(borrower.preferred_language)
    llm = make_llm(build_system_prompt(borrower, hindi_script=config.HINDI_SCRIPT_IN_VOICE))

    # ---- our three tools, plugged into Pipecat ------------------------------
    async def handle_tool(params: FunctionCallParams) -> None:
        name, args = params.function_name, dict(params.arguments or {})
        # Speak first, so there is no dead air while the tool and the next LLM call run.
        # The filler stays out of the message list, which must hold the tool result next.
        will_run = (
            # No filler when the caller has said no number yet: code is about to refuse that guess.
            (name == "verify_identity" and not session.verified and not session.locked
             and session.heard_a_number())
            or (name == "send_payment_link" and session.verified and not session.payment_link_sent)
        )
        if will_run:
            lines = config.FILLER_LINES[name]
            filler = lines.get(session.language, lines["en"])
            await params.llm.push_frame(TTSSpeakFrame(filler, append_to_context=False))
        result = await session.call_tool(name, args)     # the gate and every rule live in the session
        log.transcript.append(
            {"role": "tool", "name": name, "args": args, "result": result, "filler": will_run, "at": at()}
        )
        await params.result_callback(result)
        if session.ended:
            # The LLM should now say goodbye. If it stays silent, code says it.
            asyncio.create_task(hang_up_if_silent())

    tools = ToolsSchema(standard_tools=[
        FunctionSchema(
            name=tool["name"],
            description=tool["description"],
            properties=tool["properties"],
            required=tool["required"],
            handler=handle_tool,
        )
        for tool in TOOLS
    ])

    # ---- message list, turn-taking and silence ------------------------------
    # The call is outbound, so the list starts with the cue that makes the agent greet.
    context = LLMContext(messages=[{"role": "user", "content": opening_cue(session.language, config.HINDI_SCRIPT_IN_VOICE)}], tools=tools)
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(
        context,
        user_params=LLMUserAggregatorParams(
            vad_analyzer=SileroVADAnalyzer(params=VADParams(
                confidence=config.VAD_CONFIDENCE,
                start_secs=config.VAD_START_SECONDS,
                stop_secs=config.VAD_STOP_SECONDS,
            )),
            user_turn_strategies=_turn_strategies(),
            user_idle_timeout=config.SILENCE_PROMPT_SECONDS,
        ),
    )

    pipeline = Pipeline([
        transport.input(),      # audio from the browser
        stt,                    # audio -> text
        user_aggregator,        # adds the caller's turn to the message list
        LanguageHint(session),  # tells the LLM which language the caller just used
        llm,                    # writes the reply, or asks for a tool
        tts,                    # text -> audio
        transport.output(),     # audio to the browser
        assistant_aggregator,   # after the speaker, so it records only what was actually spoken
    ])

    latency = UserBotLatencyObserver()
    short_turn_latency = TranscriptLatencyObserver()
    worker = PipelineWorker(
        pipeline,
        params=PipelineParams(enable_metrics=True, enable_usage_metrics=True),
        observers=[latency, short_turn_latency],
    )

    # ---- transcript ---------------------------------------------------------
    @user_aggregator.event_handler("on_user_turn_started")
    async def on_user_turn_started(aggregator, strategy):
        state["silence_prompts"] = 0        # the caller spoke, so the silence count starts again

    @user_aggregator.event_handler("on_user_turn_stopped")
    async def on_user_turn_stopped(aggregator, strategy, message):
        text = _text_of(message)
        rescued = ""
        if text:
            short_turn_latency.claim_text()
        else:
            # The turn closed with no words. If the STT did confirm words that the turn missed,
            # hand them to the LLM now, so the caller is not left in silence.
            rescued = short_turn_latency.take_unclaimed_text()
        session.heard(text or rescued)      # code keeps the caller's real words, to check the date quote
        entry = {
            # No words at all means the VAD heard a sound that the STT could not turn into text.
            "role": "borrower", "text": text or rescued or "[sound, no words recognised]", "at": at(),
            "language": session.language,                       # what our code decided
            "stt_language": short_turn_latency.last_language,   # what the STT vendor reported
        }
        if rescued:
            entry["rescued"] = True
        log.transcript.append(entry)
        if rescued and not session.ended and not state["closing"]:
            logger.info(f"Caller words rescued after an empty turn: {rescued!r}")
            await worker.queue_frames([
                LLMMessagesAppendFrame(messages=[{"role": "user", "content": rescued}], run_llm=True)
            ])

    @assistant_aggregator.event_handler("on_assistant_turn_stopped")
    async def on_assistant_turn_stopped(aggregator, message):
        text = _text_of(message)
        if text:
            log.transcript.append({"role": "agent", "text": text, "verified": session.verified, "at": at()})
            state["agent_turns"] += 1
        if state["closing"]:
            return
        if session.ended:
            # end_call has saved the record and the goodbye has been spoken. Hang up.
            state["closing"] = True
            await worker.queue_frames([EndFrame()])
        elif state["agent_turns"] >= config.MAX_AGENT_TURNS:
            await close_from_code(LINE_GOODBYE, "The call reached the turn limit.")

    # ---- closing from code: the same safety nets as text mode ----------------
    async def say(line: str) -> None:
        log.transcript.append(
            {"role": "agent", "text": line, "verified": session.verified, "from_code": True, "at": at()}
        )
        await worker.queue_frames([TTSSpeakFrame(line, append_to_context=False)])

    async def close_from_code(line: str, reason: str) -> None:
        """Speak one fixed line, save an `incomplete` record if none exists, and hang up."""
        if state["closing"]:
            return
        state["closing"] = True
        session.finalize(reason)
        await say(line)
        await worker.queue_frames([EndFrame()])     # queued after the line, so the line is heard first

    async def hang_up_if_silent() -> None:
        await asyncio.sleep(config.END_CALL_HANGUP_SECONDS)
        if state["saved"]:          # the call is already over
            return
        await close_from_code(LINE_GOODBYE, "end_call was recorded.")

    @worker.event_handler("on_pipeline_error")
    async def on_pipeline_error(worker, frame):
        log.errors.append(str(frame.error))
        logger.warning(f"Pipeline error: {frame.error}")
        if frame.processor is not llm or state["closing"]:
            return
        state["llm_errors"] += 1
        if session.ended:
            await close_from_code(LINE_GOODBYE, "end_call was recorded.")
        elif state["llm_errors"] > config.LLM_RETRIES:
            await close_from_code(LINE_TECHNICAL_CLOSE, "The LLM failed during the call.")
        else:
            await say(LINE_DID_NOT_CATCH)       # the caller repeats, which is the retry

    # ---- latency ------------------------------------------------------------
    @latency.event_handler("on_latency_measured")
    async def on_latency_measured(observer, seconds):
        log.latencies.append(round(seconds, 3))
        logger.info(f"Reply latency: {seconds:.2f} s")

    @latency.event_handler("on_latency_breakdown")
    async def on_latency_breakdown(observer, breakdown):
        log.breakdowns.append(" | ".join(line.strip() for line in breakdown.turn_contribution_lines()))

    @short_turn_latency.event_handler("on_transcript_latency")
    async def on_transcript_latency(observer, seconds):
        log.transcript_latencies.append(round(seconds, 3))
        logger.info(f"Reply latency, short answer, from transcript only: {seconds:.2f} s")

    # ---- silence ------------------------------------------------------------
    @user_aggregator.event_handler("on_user_turn_idle")
    async def on_user_turn_idle(aggregator):
        if session.ended or state["closing"]:
            return
        state["silence_prompts"] += 1
        closing = state["silence_prompts"] > config.SILENCE_PROMPTS_BEFORE_CLOSE
        cue = SILENCE_CLOSE_CUE if closing else SILENCE_CHECK_CUE
        if config.LANGUAGE_HINTS:
            cue = f"{cue}\n{session.answer_in}"
        await worker.queue_frames([
            LLMMessagesAppendFrame(messages=[{"role": "user", "content": cue}], run_llm=True)
        ])

    # ---- call start and call end --------------------------------------------
    @worker.rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        await worker.queue_frames([LLMRunFrame()])      # the agent speaks first

    async def finish_call() -> None:
        """Runs once, however the call ends. Every call leaves a record and a log."""
        if state["saved"]:
            return
        state["saved"] = True
        if not session.ended:
            session.caller_gone = True
            if config.WRAP_UP_ON_HANGUP and log.transcript:
                await _wrap_up_from_transcript(session, log, borrower)
            session.finalize("The caller hung up before an outcome was recorded.")
        path = save_call(
            log,
            started_at=started_at,
            mode="voice",
            extra={
                "stt": f"{config.STT_VENDOR} {config.STT_MODEL}",
                "tts": f"{config.TTS_VENDOR} {config.TTS_MODEL} {config.TTS_VOICE}",
                "endpointing": config.ENDPOINTING_MODE,
                "voice_latency_seconds": log.latencies,     # caller stopped -> agent audio started
                "voice_latency_breakdown": log.breakdowns,
                "voice_latency_from_transcript_seconds": log.transcript_latencies,  # short answers only
                "agent_turns_voice": state["agent_turns"],
                "pipeline_errors": log.errors,
                "language_switches": session.language_switches,
            },
        )
        logger.info(f"Outcome: {session.record.outcome}. Call log: {path}")

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        await finish_call()
        await worker.cancel()

    @worker.event_handler("on_pipeline_finished")
    async def on_pipeline_finished(worker, frame):
        await finish_call()

    runner = WorkerRunner(handle_sigint=runner_args.handle_sigint)
    await runner.add_workers(worker)
    await runner.run()


async def _wrap_up_from_transcript(session: CallSession, log: VoiceCallLog, borrower) -> None:
    """The caller hung up before a record was saved. Let the LLM record the outcome.

    The live pipeline is closing, so this uses the text-mode Gemini client. It
    reads the transcript and may call end_call. Nothing is spoken.
    """
    from llm.gemini import GeminiLLM

    lines = []
    for entry in log.transcript:
        if entry["role"] == "agent":
            lines.append(f"You: {entry['text']}")
        elif entry["role"] == "borrower":
            lines.append(f"Caller: {entry['text']}")
        elif entry["role"] == "tool":
            lines.append(f"[You called {entry['name']}. Result: {entry['result'].get('status')}]")
    try:
        llm = GeminiLLM(build_system_prompt(borrower), TOOLS)
        llm.add_user("This is the call so far.\n" + "\n".join(lines))
        await record_after_hangup(session, llm, log.transcript)
    except Exception as e:      # never let the wrap-up stop the call log from being saved
        logger.warning(f"Wrap-up turn failed: {e}")
