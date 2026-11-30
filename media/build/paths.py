"""Where the video scripts read and write, relative to this repository. Override with the environment variables shown."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))                       # media/build
MEDIA = os.path.dirname(HERE)                                           # media (screenshots, narration audio)
WORK = os.environ.get("VIDEO_WORK") or os.path.join(HERE, "work")       # git-ignored: audio, frames, scenes
OUT = os.environ.get("VIDEO_OUT") or os.path.join(WORK, "output")       # NOT media/output, so a rebuild never overwrites the finished video
NARRATION = {                                                           # the committed ElevenLabs narration, one file per batch of scenes
    "b1": os.path.join(MEDIA, "Eleven_Labs", "ElevenLabs_2026-11-24T16_58_47_Alice - Clear, Engaging Educator_pre_sp100_s50_sb75_se0_b_m2.mp3"),
    "b2": os.path.join(HERE, "narration_part2.mp3"),
}
_FONT = os.environ.get("VIDEO_FONT") or "/usr/share/fonts/truetype/google-fonts/ofl/dmsans/DMSans[opsz,wght].ttf"
FONT = _FONT if os.path.isfile(_FONT) else None                         # None: the slides fall back to the system sans-serif


def narration(batch):
    """A new recording placed at WORK/<batch>.mp3 wins over the committed one."""
    own = os.path.join(WORK, f"{batch}.mp3")
    return own if os.path.isfile(own) else NARRATION[batch]
