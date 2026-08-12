import click
from pydub import AudioSegment
import eyed3
import os
import time


def parse_total_seconds(time_str: str) -> int:
    parts = list(map(int, time_str.split(":")))

    if len(parts) == 1:
        return parts[0]
    elif len(parts) == 2:
        minutes, seconds = parts
        return minutes * 60 + seconds
    elif len(parts) == 3:
        hours, minutes, seconds = parts
        return hours * 3600 + minutes * 60 + seconds
    else:
        raise ValueError(
            f'Invalid time format: "{time_str}". Required format XX:XX:XX or XX:XX'
        )


def prettify(time):
    time = time / 1000
    return f"{int(time//3600):0>2}:{int(time//60):0>2}:{int(time%60):0>2}"


@click.command()
# @click.option(
#     "--artist-first",
#     "artist_first",
#     is_flag=True,
#     help="If passed specifies that the artist name comes first in timestamps.",
# )
@click.option(
    "-t",
    "timestamps_file",
    required=True,
    help="Specifies the timestamps file. The required format is XX:XX:XX or XX:XX",
)
@click.argument("collection_filename")
def main(timestamps_file: str, collection_filename: str):
    raw_lines: list = []
    track_time_pair: dict = {}

    print("Opening collection file...")
    start_time = time.perf_counter()
    if collection_filename.startswith("/"):
        song = AudioSegment.from_mp3(collection_filename)
    else:
        song = AudioSegment.from_mp3(f"./{collection_filename}")
    end_time = time.perf_counter()
    print(f"File opened in {end_time-start_time:.6f} seconds")

    with open(timestamps_file, "r") as ts_file:
        print("Parsing timestamps...")
        for line in ts_file:
            line = line.replace("\n", "")
            raw_lines.append(line)

    for i in raw_lines:
        r = i.split(" > ")
        track_time_pair[r[0]] = r[1]

    times = [i for i in track_time_pair.keys()]
    tracks = [i for i in track_time_pair.values()]
    print("Timestamps parsed.")

    print("Starting cutting...")
    for iterator in range(len(track_time_pair.keys())):
        current_track_time = times[iterator]
        next_time = None
        try:
            next_time = times[iterator + 1]
            start_time = parse_total_seconds(current_track_time) * 1000
            end_time = parse_total_seconds(next_time) * 1000
            fragment = song[start_time:end_time]
            fragment.export(
                f"./secvences/{track_time_pair[current_track_time]}.mp3",
                format="mp3",
                bitrate="320k",
            )
            print(
                f"{tracks[iterator]} clipped {prettify(start_time)} - {prettify(end_time)}"
            )
            result_file = eyed3.load(
                f"./secvences/{track_time_pair[current_track_time]}.mp3"
            )
            result_file.tag.track_num = iterator + 1
            result_file.tag.save()
        except IndexError:
            start_time = parse_total_seconds(current_track_time) * 1000
            end_time = song.duration_seconds * 1000
            fragment = song[start_time:end_time]
            fragment.export(
                f"./secvences/{track_time_pair[current_track_time]}.mp3",
                format="mp3",
                bitrate="320k",
            )
            result_file = eyed3.load(
                f"./secvences/{track_time_pair[current_track_time]}.mp3"
            )
            result_file.tag.track_num = iterator + 1
            result_file.tag.save()
            print(
                f"{tracks[iterator]} clipped > {prettify(start_time)} - {prettify(end_time)}"
            )


if __name__ == "__main__":
    main()
