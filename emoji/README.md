# emoji

A picker of emoji for chats, notes and reactions: with a search in the language of the app, those used last, and the tone of the skin. For apps made with
[`ui`](../ui/README.md).

```sh
suraes add emoji           # writes emoji = "0.1" in suraes.toml
```

```suraes
import pkg.emoji.{EmojiPicker, Emojis}

// beside your state
emoji = Emojis()

// in the view, in a sheet or a popover
EmojiPicker(emoji, height: 360) { message += it }
```

The search knows the names and other words of each emoji in the languages that `ui` speaks: English, Indonesian, Malay, Arabic, Spanish, French, German,
Portuguese, Japanese, Chinese and Korean. English words are found in all of them. Accents and capitals do not matter.

Press an emoji with skin long to choose its tone. That tone is then used for all.

Save `emoji.recent` and `emoji.tone` and put them back when the app starts. Call `emoji.used("☕")` for those that were typed or sent another way.

## Without the picker

```suraes
let list = emoji.all("id")                 // text, name, group, version
let few = emoji.find(list, "kucing")       // the best first
```

It takes about 5 ms to read the list, and under 1 ms to search it.

## Good to know

- Emoji are drawn by the system, so they look different on each, and the newest are missing on older phones. By itself the picker offers those up to version 15
  of Emoji, of 2022. `Emojis(newest: 17.0)` offers all.
- All words together add about 0.4 MB to an app.
- Flags are not in the picker yet. Typed ones are drawn as always, and can be in `recent`.
- Short names such as `:coffee:` are not read.

The list, names and words are of Unicode 17 and CLDR 48, under the [Unicode License](LICENSE-UNICODE.txt).

See [the example](examples/message.sur).
