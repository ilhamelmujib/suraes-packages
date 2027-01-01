# geo

How far, how large, inside or not, and what is nearest: sums with places on the earth, in Suraes alone. And GeoJSON, to get them from and to a map.

```sh
suraes add geo            # writes geo = "0.1" in suraes.toml
```

```suraes
import pkg.geo
import pkg.geo.{Place}

let shop = Place(-6.9175, 107.6191)          // latitude, longitude
let home = Place(-6.8915, 107.6107)

shop.distance(home)                          // meters
shop.bearing(home)                           // 0 is north, 90 east
shop.moved(500.0, 90.0)                      // 500 m to the east
geo.circle(shop, 3000.0).contains(home)      // do we deliver there?
```

| | |
|---|---|
| `a.toward(b, 0.5)` | the place halfway |
| `geo.length(line)`, `geo.along(line, meters)` | how long a route is, and the place so far along it |
| `geo.nearest(place, line)` | where a route comes nearest to a place: how far off, and how many meters along |
| `geo.simplified(line, 10.0)` | the line with fewer places, none of those left out more than about 10 m from it |
| `Area(ring, holes: […])` | `size` in square meters, `contains(place)` |
| `geo.box(places)` | the smallest box around them, for a map to show |
| `place.written()` | `6.917° S, 107.619° E` |

All of it works across the 180th meridian. An `Area` is `@derive(Json)`, and so are `Place` and `Box`.

## GeoJSON and short lines

`geo.read(text)?` gives the features of a collection, a single one or a bare shape: each has its `shape`, `id`, and what is known `about` it
(`f.text("name")`). `geo.write(features)` is the way back. GeoJSON puts the longitude first; here the latitude is first, as people say it. Heights are left out.

`geo.packed(line)` and `geo.unpacked(text)?` are for the short text in which map and route services send a line, with `digits: 6` for those that use six.

## How exact

Distances and directions follow the slightly flat shape that GPS uses (WGS 84). Of 20,000 pairs, from a few hundred meters to half around the earth, none was
more than 0.1 mm from what GeographicLib says. Two places almost exactly opposite each other are reckoned as on a ball, and can be 0.5% off. Areas were within
0.0004% of GeographicLib for 300 shapes up to some hundreds of kilometers across; on a ball, as Turf reckons, they are up to 1% off. Inside or not agreed with
Turf for all of 6,000 places.

A distance takes less than a microsecond on an Apple laptop.

## Limits

- No roads: the nearest way over the ground is not the way a car takes.
- `contains` and `nearest` see the sides as straight on a map. For sides of hundreds of kilometers that is not the shortest way over the ground.
- No joining, cutting or widening of areas.
