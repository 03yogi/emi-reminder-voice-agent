"""Builds the three vendor services for the pipeline: STT, LLM and TTS.

This is the only place that names a vendor. To switch vendor, change
STT_VENDOR or TTS_VENDOR in config.py and add that vendor's key to .env.
Nothing else in the project changes.

After a switch, tuning starts again: pick a voice, listen, and re-measure
latency. The code change is small. The listening is not.
"""

import os

from pipecat.services.google.llm import GoogleLLMService, GoogleThinkingConfig

import config


def _key(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Add it to the .env file.")
    return value


def make_stt():
    """Speech to text. Must understand Hindi, English and a mix of both in one call."""
    if config.STT_VENDOR == "deepgram":
        from pipecat.services.deepgram.stt import DeepgramSTTService

        return DeepgramSTTService(
            api_key=_key("DEEPGRAM_API_KEY"),
            settings=DeepgramSTTService.Settings(
                model=config.STT_MODEL,
                language=config.STT_LANGUAGE,   # "multi": Hindi and English in one stream
                interim_results=True,           # early guesses, so barge-in and turn-taking react fast
                punctuate=True,
            ),
        )
    if config.STT_VENDOR == "sarvam":
        from pipecat.services.sarvam.stt import SarvamRealtimeSTTService

        return SarvamRealtimeSTTService(
            api_key=_key("SARVAM_API_KEY"),
            settings=SarvamRealtimeSTTService.Settings(language=None, mode="codemix"),
        )
    raise RuntimeError(f"Unknown STT_VENDOR '{config.STT_VENDOR}'. Use deepgram or sarvam.")


def make_tts(preferred_language: str):
    """Text to speech. One voice for the whole call, in both languages."""
    if config.TTS_VENDOR == "elevenlabs":
        from pipecat.services.elevenlabs.tts import ElevenLabsTTSService

        return ElevenLabsTTSService(
            api_key=_key("ELEVENLABS_API_KEY"),
            settings=ElevenLabsTTSService.Settings(
                model=config.TTS_MODEL,     # eleven_flash_v2_5: the low-latency model, with Hindi
                voice=config.TTS_VOICE,
                speed=config.TTS_SPEED,
            ),
        )
    if config.TTS_VENDOR == "sarvam":
        from pipecat.services.sarvam.tts import SarvamTTSService

        return SarvamTTSService(
            api_key=_key("SARVAM_API_KEY"),
            settings=SarvamTTSService.Settings(
                model=config.TTS_MODEL,
                voice=config.TTS_VOICE,
                language="hi-IN" if preferred_language == "hi" else "en-IN",
                pace=config.TTS_SPEED,
            ),
        )
    raise RuntimeError(f"Unknown TTS_VENDOR '{config.TTS_VENDOR}'. Use elevenlabs or sarvam.")


def make_llm(system_prompt: str):
    """The same Gemini model the text chat and the evals use."""
    return GoogleLLMService(
        api_key=_key("GEMINI_API_KEY"),
        settings=GoogleLLMService.Settings(
            model=config.LLM_MODEL,
            system_instruction=system_prompt,
            # Less thinking means a faster first token.
            thinking=GoogleThinkingConfig(thinking_level=config.LLM_THINKING_LEVEL),
        ),
    )
