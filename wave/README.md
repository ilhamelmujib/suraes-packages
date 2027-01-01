# wave

Shows a sound as bars: a voice message that is played from where it is touched, and a recording while it goes on. For apps made with
[`ui`](../ui/README.md).

```sh
suraes add wave            # writes wave = "0.1" in suraes.toml
```

```suraes
import pkg.wave
import pkg.wave.{Heard, VoiceMessage, WaveLive, WaveView}

// beside your state
player = ui.audioPlayer()
shape = wave.open("voice.wav")?

// in the view: a button, the bars and the time
VoiceMessage(shape, "voice.wav", player)
```

Many messages can share one player. The one that is pressed is loaded into it, and the one before stops. Touching the bars of a message goes to that place.

Only the bars, for a player of your own:

```suraes
WaveView(shape, position: player.state.get().position, height: 80) { player.seek(it) }
```

A screen reader gets the bars as a slider with the time, and its steps are five seconds.

## Which files

`wave.open` reads WAV: 8, 16, 24 and 32 bits, and 32 and 64 bits with a fraction, with any number of channels. A file that is still being written, or was cut
off, is read as far as it goes. It is read a part at a time, so an hour of sound takes no more memory than a minute.

**MP3, M4A and other packed files are not read**: they give `.notWav`. For a recording made in the app this does not matter, as its shape is taken while it is
recorded (below). For a file from elsewhere, make the shape where a WAV of it is at hand, such as on your server.

## Recording

```suraes
// beside your state
recorder = ui.audioRecorder()
heard = Heard()

// in the view
WaveLive(heard, recorder.state.get())

// when it is done, for M4A as well
recorder.stop { r -> send(r, heard.wave()) }

// before the next one
heard.clear()
```

`WaveLive` tells `heard` how loud it is each time it is shown. Where nothing is shown, call `heard.hear(recorder.state.get())` yourself.

## Sending the shape

A `Wave` is small: how long, how loud, and 200 numbers from 0 to 255. Send it with the message, so that the bars are there before the sound is.

```suraes
let text = shape.packed()            // 276 letters
let shape = Wave.unpacked(text)      // nil for anything else
```

The loudest place of a sound is always as high as the view, however softly somebody speaks; `loudest` has how loud it was. Made from numbers of your own:
`Wave.of(peaks, seconds)`.

## Not in it

Cutting, mixing or changing sound, a picture of its pitches (a spectrogram), and regions to mark.

See [the example](examples/chat.sur).
