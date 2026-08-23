import os
import time

import click
from pydub import AudioSegment

from track_segment import TrackSegment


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


class WrongTimestampFormat(Exception):
    pass


@click.command()
@click.option(
    "-t",
    "timestamps_file",
    required=True,
    help="Specifies the timestamps file. The required format is XX:XX:XX or XX:XX",
)
@click.option(
    "-i",
    "--invert",
    is_flag=True,
    default=False,
    help="Inverts the order of artist and title, by default it's artist - title",
)
@click.option(
    "-n", "--number", is_flag=True, default=False, help="Numbers the tracks if true"
)
@click.option("-a", "--dont-tag", is_flag=True, default=False)
@click.argument("collection_filename")
def main(
    timestamps_file: str,
    invert: bool,
    number: bool,
    dont_tag: bool,
    collection_filename: str,
):
    flags = {"invert": invert, "number": number, "dont_tag": dont_tag}
    print(flags)
    time_track_pair: dict = {}

    print("Opening collection file...")
    start_time = time.perf_counter()
    if collection_filename.startswith("/"):
        song = AudioSegment.from_mp3(collection_filename)
    else:
        song = AudioSegment.from_mp3(f"./{collection_filename}")
    end_time = time.perf_counter()
    print(f"File opened in {end_time - start_time:.6f} seconds")

    timestamps_file_contents = []
    with open(timestamps_file, "r") as f:
        timestamps_file_contents = f.readlines()
        f.close()

    print("Parsing timestamps...")
    for line in timestamps_file_contents:
        line_index = timestamps_file_contents.index(line)
        # new line characters mess up the naming
        new_line = line.strip()
        timestamps_file_contents[line_index] = new_line

    for i in timestamps_file_contents:
        try:
            lh, rh = i.split(" > ")
            time_track_pair[lh] = rh
        except ValueError:
            raise WrongTimestampFormat("Invalid timestamp format")

    times = [i for i in time_track_pair]
    tracks = [i for i in time_track_pair.values()]
    print("Timestamps parsed.")

    segments: list[TrackSegment] = []

    print("Starting assembling...")
    for iterator in range(len(times)):
        current_track_time = times[iterator]
        next_time = None
        try:
            next_time = times[iterator + 1]
            start_time = parse_total_seconds(current_track_time) * 1000
            end_time = parse_total_seconds(next_time) * 1000
            try:
                artist, title = tracks[iterator].split(" - ")
                segments.append(
                    TrackSegment(start_time, end_time, artist, title, flags)
                )
            except ValueError:
                segments.append(
                    TrackSegment(start_time, end_time, "", tracks[iterator], flags)
                )
        except IndexError:
            start_time = parse_total_seconds(current_track_time) * 1000
            end_time = song.duration_seconds * 1000
            try:
                artist, title = tracks[iterator].split(" - ")
                segments.append(
                    TrackSegment(start_time, end_time, artist, title, flags)
                )
            except ValueError:
                segments.append(
                    TrackSegment(start_time, end_time, "", tracks[iterator], flags)
                )

    os.makedirs("./secvences", exist_ok=True)
    track_nr = 1
    for s in segments:
        if flags["number"] == True:
            s.number = track_nr
            track_nr += 1
        print(s.save_fragment(song))


if __name__ == "__main__":
    main()
