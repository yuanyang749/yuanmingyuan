# SPDX-FileCopyrightText: 2026 Delroy
# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional raw Mandarin takes. The film build uses the already edited audio."""
import argparse,io,os,wave
from pathlib import Path
from google import genai
from google.genai import types

# First cue -> (last cue, target seconds). The fountain close-up has a separate take.
blocks={1:(10,39),11:(20,48),21:(29,42),30:(38,43),39:(46,41),47:(55,44),
        56:(65,48),59:(62,15),66:(72,34),73:(78,32)}
profile="""Read the following lines in flawless Standard Mandarin in the voice of a veteran Chinese national television documentary announcer in his late fifties. Deep, mature, velvety bass-baritone with ample chest resonance. Measured and dignified, clear standard diction, firm low sentence endings. Make the scene come alive with quiet authority. Let the last words land without dragging, keep the energy through the sentence, take a distinct breath between lines, and let the fountains at noon bring a restrained swell of power. Dry professional studio voice only. Read only the Chinese text below, exactly as written, about {seconds} seconds:"""
clock="""# AUDIO PROFILE
A veteran Chinese male national television announcer, age 55 to 60, recording the flagship historical documentary promo for a Chinese imperial garden. Mature low baritone, resonant chest voice, refined depth, calm authority and a sense of the passage of time. Professional studio close mic, dry, no ambient sounds.
# DIRECTOR'S NOTES
Use impeccable standard Mainland Mandarin, with the vocal poise of a seasoned national broadcaster. 浑厚沉稳，气息扎实，字头有力，音节圆润连贯，字尾收得干净。开头沉着铺陈，“流水”稍作延展，语势落在“报时”。报时的数字读得自然清楚。“午时”短而稳。“正午”之后停半拍，视野打开，“十二道水柱”渐强，“一齐升起”声音饱满，坚定收束。庄重克制，有历史纵深。不要耳语，不拖腔，不要年轻化，也不要广告叫卖感。
Allow a little silence between sentences and keep it flowing as a single performance. About 15 seconds. Speak only the Mandarin transcript below, verbatim.
# TRANSCRIPT"""

def prompt(first):
    last,seconds=blocks[first]
    style=profile.format(seconds=seconds)
    if first==59:
        style=clock
    elif first!=56:
        style=style.replace('let the fountains at noon bring a restrained swell of power',
                            'convey the majesty of the Qing imperial gardens with quiet conviction')
    rows=Path(__file__).with_name('narrative.tsv').read_text().splitlines()
    return '\n'.join([style]+[row.split('\t')[1] for row in rows[first-1:last]])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=int,choices=blocks,help='First cue of the take')
    first=parser.parse_args().first
    path=Path('work/algenib')/f'{first}.wav'
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        parser.error(f'{path} already exists')
    voice=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name='Algenib'))
    config=types.GenerateContentConfig(response_modalities=['AUDIO'],speech_config=types.SpeechConfig(voice_config=voice))
    with genai.Client(vertexai=True,project=os.environ['GOOGLE_CLOUD_PROJECT'],location='global') as client:
        response=client.models.generate_content(model='gemini-3.8-flash-tts',contents=prompt(first),config=config)
    audio=b''.join(p.inline_data.data for p in response.candidates[0].content.parts if p.inline_data and p.inline_data.data)
    with wave.open(io.BytesIO(audio)) as wav:
        assert (wav.getframerate(),wav.getnchannels(),wav.getsampwidth())==(24000,1,2)
    path.write_bytes(audio)
    print(path)
