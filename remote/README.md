# remote

**Lists that come from a server, page after page:** loading, there, failed, and old but still shown, as with TanStack Query and Paging.
Changes show at once and are taken back when the server refuses. For apps made with [ui](../ui).

```sh
suraes add remote      # or remote@0.1.0
```

Needs Suraes 0.7.

## Quick start

```suraes
import pkg.remote
import pkg.remote.{Page}

let stories = remote.pages(id: { s: Story -> "{s.id}" }) { cursor: Int? -> api.stories(cursor) }

stories.show()      // the first page, unless it was asked for
stories.more()      // the next one: for `onEnd` of a ListView
stories.refresh()   // the first again; the old ones stay until it comes
stories.items()
stories.status()    // .idle, .loading, .ready or .failed(why, _)

stories.change("7", { s -> s.with(isLiked: true) }) { api.like(7) }
```

`api.stories` gives a `Page(items:, next:)`; `next` is what the server wants to hear for the page after it, `nil` at the end. The function runs
off the UI thread, and a view that reads the list is drawn again when the answer is there. [`examples/stories.sur`](examples/stories.sur) is a
whole screen. Call `close()` when the screen goes.

## What it takes care of

- **A page is asked for once**, however often the end of the list comes near, and however many screens call `show()` on the same list.
- **What is there stays** while it is asked for again, and when that fails.
- **An answer that comes too late is dropped:** the second page of the list before a refresh does not end up in the new one.
- **An item on two pages shows once**, by its `id`.
- **A page that failed waits** for `retry()`, which asks for that page and not for the first.
- **A refused change is taken back alone.** Other changes stay, and so does what came meanwhile. `problem()` says why.

The function that makes a change may run more than once: let it say what the item becomes (`isLiked: true`), not the step (`likes + 1`).

## In a screen with a store

`Paged` is the same list as a value, for a [reducer](../ui/STATE.md): events go in, and the list comes out with the question to ask, if there is one.

```suraes
public typealias Stories = Paged[Story, Int, AppError]

// in the state:    stories: Stories = Paged()
// in the intents:  stories(ListEvent[Story, Int, AppError])
// in the effects:  fetch(Ask[Int])

.stories(e) -> {
    let (l, asks) = s.stories.after(e) { x -> "{x.id}" }
    n.stories = l
    return (n, asks.map { a -> StoryEffect.fetch(a) })
}

// in the store
.fetch(ask) -> to.latest("stories", work, { repo.stories(ask.cursor) }) { r -> .stories(ask.came(r)) }
```

The view sends `.stories(.endNeared)`, `.stories(.refreshPulled)` and `.stories(.retryPressed)`. `.keptLoaded(items)` shows what was kept on the
device and asks for the first page. What several screens show stays the business of the repository, which tells them all with `ui.changes`;
`edited` brings such a change into the list.

## Limits

- Nothing is written to the device, and a change does not wait for the network: without one it is refused.
- Lists only. One value from the server is a `Load` of ui.
- It does not merge changes made on two devices.

[`examples/voice-feed`](../examples/voice-feed) uses `Paged` for its feed.
