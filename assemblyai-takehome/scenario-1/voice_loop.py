"""Minimal reference: AssemblyAI streaming STT + TTS for a telephony voice agent.

Runs one turn of a phone call end to end, with no microphone or Twilio account:

  1. A caller line is synthesized as 8 kHz mu-law, the format Twilio Media Streams sends.
  2. That audio is streamed to streaming STT in real time.
  3. Relay's own turn detector decides the caller is done -> ForceEndpoint -> final transcript.
  4. Relay's LLM writes a reply (stubbed) -> TTS speaks it in the caller's language.

Usage:
    export ASSEMBLYAI_API_KEY=...
    python voice_loop.py            # English caller
    python voice_loop.py spanish    # Spanish caller
"""

import asyncio
import os
import struct
import sys

import assemblyai as aai
from assemblyai.streaming.v3 import (
    AsyncRealTimeTranscriber,
    Encoding,
    RealTimeEvents,
    RealTimeParameters,
    TurnEvent,
)

API_KEY = os.environ["ASSEMBLYAI_API_KEY"]

# Twilio Media Streams audio: 8 kHz, 8-bit mu-law, mono. One byte per sample.
SAMPLE_RATE = 8000
CHUNK_BYTES = SAMPLE_RATE // 10  # 100 ms per chunk (STT accepts 20-1000 ms)
MULAW_SILENCE = b"\xff"

CALLER_LINES = {
    "english": "Hi, I need to move my appointment. My number is 415 555 0134.",
    "spanish": "Hola, necesito cambiar mi cita. Mi número es 415 555 0134.",
}
LANGUAGE_NAMES = {"en": "english", "es": "spanish"}  # STT code -> TTS language


async def speak(text: str, language: str) -> bytes:
    """Text -> 8 kHz mu-law audio, over one TTS WebSocket session."""
    config = aai.TTSConfig(
        language=language,  # the voice defaults to that language's default voice
        encoding=aai.TTSEncoding.pcm_mulaw,
        sample_rate=SAMPLE_RATE,
    )
    async with aai.AsyncTTSSession(config, api_key=API_KEY) as tts:
        # In production keep one session open per call and play each chunk as it
        # arrives; tts.cancel() stops speech mid-sentence when the caller barges in.
        return b"".join([chunk async for chunk in tts.speak(text)])


async def transcribe(audio: bytes) -> TurnEvent:
    """8 kHz mu-law audio -> the final transcript of one caller turn."""
    finals: asyncio.Queue[TurnEvent] = asyncio.Queue()

    def on_turn(client: AsyncRealTimeTranscriber, turn: TurnEvent) -> None:
        if turn.end_of_turn:
            finals.put_nowait(turn)  # the final: formatted, most accurate
        else:
            print(f"  partial: {turn.transcript}")

    stt = AsyncRealTimeTranscriber(api_key=API_KEY)
    stt.on(RealTimeEvents.Turn, on_turn)
    stt.on(RealTimeEvents.Error, lambda client, error: print(f"  STT error: {error}"))

    await stt.connect(
        RealTimeParameters(
            speech_model="assemblyai-stt-3-7-realtime-agent",
            encoding=Encoding.pcm_mulaw,
            sample_rate=SAMPLE_RATE,
            mode="manual",  # Relay owns turn detection; the server never ends a turn itself
            language_detection=True,  # report the language spoken in each turn
        )
    )
    try:
        # Send audio at real-time pace, as it would arrive from a live call. The
        # trailing half second of silence is the pause Relay's VAD would hear.
        audio += MULAW_SILENCE * (SAMPLE_RATE // 2)
        # Pad to a whole chunk: STT rejects messages shorter than 20 ms.
        audio += MULAW_SILENCE * (-len(audio) % CHUNK_BYTES)
        for start in range(0, len(audio), CHUNK_BYTES):
            await stt.stream(audio[start : start + CHUNK_BYTES])
            await asyncio.sleep(CHUNK_BYTES / SAMPLE_RATE)

        # Relay's turn detector fires here: end the turn now and get the final.
        await stt.force_endpoint()
        return await asyncio.wait_for(finals.get(), timeout=10)
    finally:
        # Always terminate: streaming is billed for as long as the socket is open.
        await stt.disconnect(terminate=True)


def agent_reply(transcript: str, language: str) -> str:
    """Stand-in for Relay's LLM."""
    if language == "spanish":
        return f"Entendido. Usted dijo: {transcript}"
    return f"Got it. You said: {transcript}"


def save_wav(path: str, mulaw_audio: bytes) -> None:
    """Wrap raw 8 kHz mu-law bytes in a WAV header (format 7 = mu-law) so any player opens it."""
    size = len(mulaw_audio)
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + size, b"WAVE",
        b"fmt ", 16, 7, 1, SAMPLE_RATE, SAMPLE_RATE, 1, 8,
        b"data", size,
    )  # fmt: skip
    with open(path, "wb") as f:
        f.write(header + mulaw_audio)


async def main() -> None:
    caller_language = sys.argv[1] if len(sys.argv) > 1 else "english"

    print(f"Caller says:  {CALLER_LINES[caller_language]}")
    caller_audio = await speak(CALLER_LINES[caller_language], caller_language)
    save_wav("caller.wav", caller_audio)

    turn = await transcribe(caller_audio)
    print(f"STT heard:    {turn.transcript}  (language: {turn.language_code})")

    reply_language = LANGUAGE_NAMES.get(turn.language_code, "english")
    reply = agent_reply(turn.transcript, reply_language)
    print(f"Agent says:   {reply}")
    save_wav("reply.wav", await speak(reply, reply_language))

    print("Saved caller.wav and reply.wav")


if __name__ == "__main__":
    asyncio.run(main())
