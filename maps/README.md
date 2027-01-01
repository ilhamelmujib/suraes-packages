# maps

A map in an app made with [`ui`](../ui/README.md), drawn by the app itself: pins, routes, areas and where I am, without a map library of the phone and without
a page in a page. Places are those of [`geo`](../geo/README.md).

```sh
suraes add maps            # writes maps = "0.1" in suraes.toml
```

```suraes
import pkg.geo.{Place}
import pkg.maps
import pkg.maps.{MapView, Pin, Source}

// beside your state
map = maps.ground(
    Source("https://tiles.example.com/\{z\}/\{x\}/\{y\}\{r\}.png", credit: "© Example", app: "Courier/1.0 (help@example.com)"),
    at: Place(-6.9175, 107.6191), zoom: 13.0,
)

// in the view
MapView(map, pins: [Pin("shop", Place(-6.9175, 107.6191), "Our shop")], flex: 1) { press ->
    when press {
        .pin(id) -> chosen = id
        .ground(_) -> chosen = ""
    }
}
```

It is moved with a finger or the mouse, and zoomed with two fingers, the wheel, a double press, the buttons, or `+` and `-`; the arrows move it too.

## On the map

| | |
|---|---|
| `Pin(id, place, title)` | a mark. `mark: "3"` puts a number in it, `isChosen` makes it larger and shows its title. Pins too close to tell apart become one with their number, which a press pulls apart |
| `Line(places)` | a route; `geo.unpacked(text)?` reads what route services send |
| `Field(area)` | an area, with its holes: a zone for deliveries, `geo.circle(shop, 3000.0)` |
| `Here(place, exact: 20.0)` | where the person is, and how far that can be off. Ask `ui` for it |

`map.show(places)` shows all of them, `map.fly(place, zoom: 15.0)` goes to one, and `map.box` is the part that is seen, to ask your server for what lies there.

## Where the map comes from

This package brings no map. It shows one from a server of map pictures ("tiles", by `\{z\}/\{x\}/\{y\}`), and that server has terms: read them. Nearly all want their name
on the map: `credit` is always shown, and `creditLink` opens when it is pressed. The public server of OpenStreetMap wants to know which app asks (`app`), is
meant for small use, and forbids fetching areas beforehand. For an app with many people use a service that sells this, or a server of your own.

Or draw it yourself: `Source(credit: …, draw: \{ z, x, y, scale, isDark -> picture \})` is asked for each piece, off the thread of the window. `dark` is the address of a
map for the night, where a server has one.

## Without a network

What was seen is kept on the device and shown again; after a week it is asked for anew, and the old picture stays when there is no answer. `map.isOffline`
says that the last one could not be had. The folder holds at most 300 MB, cut to that at each start.

`map.keep(area, from: 10, to: 15)` fetches an area beforehand, if the server allows it; `map.count(…)` says how many pictures that is. Give such a map a
`folder` of its own, in `ui.dataFolder()`, since the system may empty the other one.

## Limits

- Pictures only: no vector tiles, so names do not turn or grow smoothly, and the map does not tilt or turn.
- No routes and no search for addresses: ask a service, and show what it says.
- A list beside the map helps people who cannot see it: a screen reader hears the titles of the first twenty pins, but cannot go through them.
- Tried with a server on the same computer and with the world of [Natural Earth](https://www.naturalearthdata.com), not yet on a phone or with a public server.
