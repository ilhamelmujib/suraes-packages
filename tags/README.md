# tags

Reads what a sound file says about itself: title, artist, album, cover and how long it is. For MP3, M4A, FLAC, Ogg Vorbis and Opus.

```sh
suraes add tags            # writes tags = "0.1" in suraes.toml
```

```suraes
import pkg.tags

let t = tags.open("song.mp3")?
print("{t.artist}: {t.title} ({t.year}), {t.seconds} seconds")
if let c = t.cover { fs.writeBytes("cover", c.bytes)? }    // c.mime is "image/jpeg"
```

The fields are the same for each kind of file: `title`, `artist`, `album`, `albumArtist`, `composer`, `genre`, `date`, `year`, `comment`, `lyrics`, `track` of
`tracks`, `disc` of `discs`, `seconds`, `pictures` and `cover`. What a file does not say is `""` or `0`. Where there are several artists they are joined with a comma.

The kind is found by what is in the file, not by its name. A file of another kind gives `.unknownKind`.

## Files that are somewhere else

Only the parts that hold the tags are read, not the whole song. So a file on a server can be asked without loading it, when the server gives parts:

```suraes
let t = tags.from(Source(size: size, at: { from, count -> partOf(address, from, count) }))?
```

`tags.read(bytes)` is for a file that is in memory already.

## How long it is

M4A, FLAC and Ogg say it. An MP3 often does not: then the first frames are looked at, and when they are not all of one size the whole file is counted.

## Not in it

- Changing tags.
- WMA, APE, WavPack and WAV. Tags of the kind "APEv2" in an MP3.
- Chapters, ratings and how loud a song should be played.

See [the example](examples/songs.sur), which lists a folder.
