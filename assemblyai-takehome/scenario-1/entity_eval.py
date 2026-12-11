"""Tiny entity-accuracy check: do key terms help on the words voice agents get wrong?

Step 1, record yourself reading each phrase (Enter to start, Enter to stop):
    python entity_eval.py record

Step 2, transcribe every recording twice, without and with key terms, and score it:
    python entity_eval.py run

A phrase passes when the transcript contains its entity. Results go to eval_results.md.
"""

import asyncio
import os
import re
import sys
import time
import wave

from assemblyai.streaming.v3 import (
    AsyncRealTimeTranscriber,
    RealTimeEvents,
    RealTimeParameters,
    TurnEvent,
)

SAMPLE_RATE = 16000
MAX_SECONDS = 30  # longest a single recording can be
AUDIO_DIR = "eval_audio"

# (what to read aloud, the entity that must come out right)
PHRASES = [
    ("The park is on County Road 3S.", "County Road 3S"),
    ("It's just off Farm to Market 1488.", "Farm to Market 1488"),
    ("My callback number is 936 555 0142.", "936-555-0142"),
    ("The address is 14207 Kuykendahl Road.", "14207 Kuykendahl"),
    ("My name is Siobhan Nguyen.", "Siobhan Nguyen"),
    ("The lot is in Waxahachie, Texas.", "Waxahachie"),
    ("It's the Pecan Grove mobile home park.", "Pecan Grove"),
    ("I'm in unit 3B, not 3D.", "3B, not 3D"),
    ("I take metoprolol every morning.", "metoprolol"),
    ("Email me at j.okafor82@gmail.com.", "j.okafor82@gmail.com"),
]
# Key terms are for names and domain words. Numbers and emails are left to the model.
KEYTERMS = ["County Road 3S", "Farm to Market", "Kuykendahl", "Siobhan Nguyen",
            "Waxahachie", "Pecan Grove", "metoprolol"]  # fmt: skip


def audio_path(index: int) -> str:
    return os.path.join(AUDIO_DIR, f"phrase_{index:02d}.wav")


def record() -> None:
    import sounddevice as sd  # only needed for recording

    os.makedirs(AUDIO_DIR, exist_ok=True)
    index = 0
    while index < len(PHRASES):
        phrase = PHRASES[index][0]
        input(f'\n[{index + 1}/{len(PHRASES)}] Press Enter to START, then read:  "{phrase}"')
        audio = sd.rec(MAX_SECONDS * SAMPLE_RATE, samplerate=SAMPLE_RATE, channels=1, dtype="int16")
        started = time.monotonic()
        input("  RECORDING... press Enter when you have finished speaking")
        sd.stop()
        audio = audio[: int((time.monotonic() - started) * SAMPLE_RATE)]

        seconds = len(audio) / SAMPLE_RATE
        if seconds < 1 or abs(audio).max() < 1000:  # too short, or the microphone heard nothing
            print(f"  That was {seconds:.1f} s and very quiet. Let's redo this one.")
            continue
        with wave.open(audio_path(index), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)  # 16-bit
            f.setframerate(SAMPLE_RATE)
            f.writeframes(audio.tobytes())
        print(f"  saved {seconds:.1f} s")
        index += 1


async def transcribe_all(keyterms: list[str]) -> list[str]:
    """Transcribe every recording over ONE session and return one transcript per phrase."""
    finals: asyncio.Queue[TurnEvent] = asyncio.Queue()

    def on_turn(client: AsyncRealTimeTranscriber, turn: TurnEvent) -> None:
        if turn.end_of_turn:
            finals.put_nowait(turn)

    stt = AsyncRealTimeTranscriber(api_key=os.environ["ASSEMBLYAI_API_KEY"])
    stt.on(RealTimeEvents.Turn, on_turn)
    await stt.connect(
        RealTimeParameters(
            speech_model="assemblyai-stt-3-7-realtime-agent",
            sample_rate=SAMPLE_RATE,
            mode="manual",  # we end each turn ourselves, once the clip has been sent
            keyterms_prompt=keyterms or None,
        )
    )
    transcripts = []
    try:
        for index in range(len(PHRASES)):
            with wave.open(audio_path(index), "rb") as f:
                audio = f.readframes(f.getnframes())
            chunk = SAMPLE_RATE * 2 // 10  # 100 ms of 16-bit audio
            # Add half a second of silence, the pause a turn detector would wait for,
            # then pad to a whole chunk: STT rejects messages shorter than 20 ms.
            audio += b"\x00" * SAMPLE_RATE
            audio += b"\x00" * (-len(audio) % chunk)
            for start in range(0, len(audio), chunk):
                await stt.stream(audio[start : start + chunk])
                await asyncio.sleep(0.1)  # real-time pace
            await stt.force_endpoint()
            turn = await asyncio.wait_for(finals.get(), timeout=15)
            transcripts.append(turn.transcript)
            print(f"  {index + 1}/{len(PHRASES)}: {turn.transcript}")
    finally:
        await stt.disconnect(terminate=True)
    return transcripts


def contains(transcript: str, entity: str) -> bool:
    """Compare letters and digits only, so '936 555 0142' matches '936-555-0142'."""
    squash = lambda text: re.sub(r"[^a-z0-9]", "", text.lower())
    return squash(entity) in squash(transcript)


async def run() -> None:
    plain = await transcribe_all(keyterms=[])
    boosted = await transcribe_all(keyterms=KEYTERMS)

    rows = ["| Entity | No key terms | With key terms |", "| - | - | - |"]
    score_plain = score_boosted = 0
    for (_, entity), a, b in zip(PHRASES, plain, boosted):
        ok_a, ok_b = contains(a, entity), contains(b, entity)
        score_plain += ok_a
        score_boosted += ok_b
        rows.append(f"| {entity} | {'✅' if ok_a else '❌'} {a} | {'✅' if ok_b else '❌'} {b} |")
    rows.append(f"| **Correct** | **{score_plain}/{len(PHRASES)}** | **{score_boosted}/{len(PHRASES)}** |")

    report = "\n".join(rows)
    print(report)
    with open("eval_results.md", "w") as f:
        f.write(report + "\n")


if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "record":
        record()
    elif command == "run":
        asyncio.run(run())
    else:
        print(__doc__)
