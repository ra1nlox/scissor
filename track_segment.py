import eyed3
from pydub import AudioSegment


class TrackSegment:
    def __init__(
        self, timestamp: int, next_timestamp: int, artist: str, title: str, flags: dict
    ):
        # Should be in seconds
        self.starts_at = timestamp
        self.ends_at = next_timestamp
        self.artist = artist
        self.title = title
        self.flags = flags
        self._number = ""

    @property
    def number(self):
        return self._number

    @number.setter
    def number(self, value):
        self._number = value

    def __prettify(self, time):
        time = time / 1000
        return f"{int(time // 3600):0>2}:{int(time // 60):0>2}:{int(time % 60):0>2}"

    def save_fragment(self, song: AudioSegment):
        fragment = song[self.starts_at : self.ends_at]
        if self.flags["number"]:
            formated_nr = f"{self._number}. "
        else:
            formated_nr = ""
        self.filename = (
            f"./secvences/{formated_nr}{self.artist} - {self.title}.mp3"
            if not self.flags["invert"]
            else f"./secvences/{formated_nr}{self.title} - {self.artist}.mp3"
        )
        fragment.export(
            self.filename,
            format="mp3",
            bitrate="320k",
        )
        if not self.flags["dont_tag"]:
            self.insert_tags()

        return f"{self.artist} - {self.title} clipped {self.__prettify(self.starts_at)} - {self.__prettify(self.ends_at)}"

    def insert_tags(self):
        file = eyed3.load(self.filename)
        file.tag.track_num = self._number if self._number != "" else None
        file.tag.artist = self.artist
        file.tag.title = self.title
        file.tag.save()
