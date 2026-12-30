# parallel

Work that waits for others, such as downloads: several pieces at a time and not more, the urgent one first, none twice.

```sh
suraes add parallel             # writes parallel = "0.1" in suraes.toml
```

## A list, until one fails

```suraes
import pkg.parallel

let sizes = parallel.all(files, atOnce: 4) { upload(it) }?
```

The results come in the order of the list. After the first error nothing new is begun, and what is on its way is stopped at
the next place where it waits (a socket, a channel, `time.sleep`); that error is the result.

When the others should go on, the standard library does it: `channel.map(files, atOnce: 4) { upload(it) }` gives a result
for each. For work that computes in place of waiting there is `files.parMap(f)`.

## One line for the whole app

```suraes
import pkg.parallel.{Queue}

let pictures = Queue[String, Picture](atOnce: 4)

let p = pictures.run(address) { load(address) }              // waits for its turn, and gives the picture
let q = pictures.run(address, rank: 1.0) { load(address) }   // goes before those with a lower rank
```

- Whoever asks, no more than four are loaded at the same time.
- Two that want the same key at the same time get one result, and the work is done once. Nothing is kept afterwards: that is
  what [`cache`](../cache) is for.
- Asked for again with a higher rank, work that still waits moves ahead, as a picture that has come into view should.
- A task that is cancelled leaves the line. If it was at work already, the next who wants the same does it.

`waiting` and `running` say how many there are. When the work can fail, its result is a `Result`:
`Queue[Int, Result[File, String]]`.

[examples/pictures.sur](examples/pictures.sur) shows both.

## What it does not do

- Outlive the program: that is [`jobs`](../jobs).
- Limit how much is done in a minute: that is [`ratelimit`](../ratelimit).
- Start work inside work of the same queue: when all places are taken by those that wait for it, it never comes.
