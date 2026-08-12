# Scissor

Yep. Just one.

# Requirements

This program uses pyenv to manage its python version.

It requires python 3.13.11 to work.

All other requirements can be observed in `requirements.txt`

# Usage

## Setup the workspace

```bash
> git clone https://github.com/ra1nlox/scissor.git

> cd scissor

> python -m venv ./

> source ./bin/activate # or whatever you use

> pyenv install # or, if you already have it, it should work automatically

> pip install -r requirements.txt
```

## Use the program

```bash
> python main.py -t timestamps.txt filename.mp3
```

## Example of `timestamps.txt`

```
">" separates timestamp from other stuff.
"-" separates artist name from track name.
Each item must begin on a new line.
The leading zeros (for hours, when they're not present) are not mandatory.

00:00:00 > artist - track name 1
00:02:28 > artist - track name 2
00:05:24 > artist 2 - track name 3
00:08:69 > artist 3 - track name 4
00:11:54 > artist 4 - track name 5
```

# Future

This utility is not **perfect**, and may not work in some circumstances. Submit issues, or fork the project, if you want.

# Know issues, bugs and missing features

1. Tracks are numbered automatically whether it is the same album/artist or isn't.
2. There is no way to set advanced tags (album name, year, genre, etc.).
3. There is no way to set custom fragments (start-end). Currently, the end of a fragment is the start of the next.
