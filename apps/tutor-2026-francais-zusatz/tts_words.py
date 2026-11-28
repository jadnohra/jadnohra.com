"""Render one clip with edge-tts and save word timings next to it.

usage (with the edge-tts tool's own python):  tts_words.py <voice> <rate> <text> <out.mp3>
writes <out.mp3> and <out>.json = [[start_ms, end_ms, "word"], ...]
"""
import asyncio, json, sys
import edge_tts

async def main(voice, rate, text, out):
    com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    words = []
    with open(out, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start = chunk["offset"] / 10000            # 100 ns ticks -> ms
                words.append([round(start), round(start + chunk["duration"] / 10000), chunk["text"]])
    with open(out[:-4] + ".json", "w", encoding="utf-8") as f:
        json.dump(words, f, ensure_ascii=False, separators=(",", ":"))

asyncio.run(main(*sys.argv[1:5]))
