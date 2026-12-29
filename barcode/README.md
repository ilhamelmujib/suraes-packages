# barcode

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/barcode-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="codes" src="https://img.shields.io/badge/codes-QR%2C%20EAN%2C%20UPC%2C%20128%2C%2039%2C%20ITF-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**QR codes and barcodes, made and read out of photos:** turned, slanted, crumpled or not sharp. One package for both, where most languages need two and a C library. No C library here, no other package.

```sh
suraes add barcode          # or barcode@0.1.0
```

Needs Suraes 0.7.

## Making

```suraes
import pkg.barcode
import std.fs

fun main() fails {
    let code = barcode.qr("https://example.com/orders/1234")?
    fs.writeText("order.svg", code.svg())?
    fs.writeBytes("order.png", code.png(dot: 8))?
    print(code.terminal())
}
```

| | |
|---|---|
| `barcode.qr(text, .high)` | a QR code; with a higher repair (`.low`, `.medium`, `.quartile`, `.high`) more of it may be dirty |
| `barcode.qrBytes(bytes)` | a QR code of any bytes |
| `barcode.qr(barcode.wifi("Guests", "secret"))` | lets a phone join a Wi-Fi network |
| `barcode.ean13("400638133393")` | what is on nearly every product; the check digit is added, or checked when it is there |
| `barcode.ean8(…)`, `barcode.upcA(…)`, `barcode.itf14(…)` | small products, North America, cartons |
| `barcode.code128("Order #A-2026/123")` | any ASCII text: parcels, tickets |
| `barcode.code39(…)`, `barcode.itf(…)` | for machines that know nothing newer |

Each gives a `Barcode`: `svg(color:, background:, height:, label:)`, `png(dot:, height:)`, `terminal()`, and its `dots` to draw it yourself. A QR code is as small as its text allows: digits, capital letters and other letters are packed each in their own way, and room that is left goes to a higher repair.

For a PDF, [pdf](../pdf/) has its own `Qr`.

## Reading

```suraes
import pkg.barcode
import pkg.image

fun main() fails {
    let photo = image.read("shelf.jpg")?.toGray().to8Bit()
    for found in barcode.read(photo.data, photo.width, photo.height) {
        print("{found.kind}: {found.text} at {found.corners[0]}")
    }
}
```

`read` takes shades of gray, one byte for each pixel, so that it works with [image](../image/), with a camera and with a screenshot. It finds all codes in the picture. `only: [.qr]` leaves the other kinds out, and `thorough: false` looks once and quickly, for the frames of a camera.

A picture never stops the program, whatever is in it: what cannot be read is not in the list.

## Good to know

- An EAN-13 that begins with 0 and a UPC-A are the same lines. `read` gives it as `.upcA` with 12 digits; with `only: [.ean13]` it has 13.
- Code 39 and ITF have no check of their own, so a wrong reading cannot be told for sure. Three clear rays must agree on them.
- What a QR code says comes from a stranger. Show an address before it is opened.

## Not there

- Data Matrix, Aztec, PDF417, Micro QR, Codabar, Code 93 and GS1 DataBar.
- Codes of lines that are light on dark. (QR codes are read both ways.)
- QR codes of several parts are read one by one, not joined.
- Characters of a QR code in rarer sets than UTF-8, ISO 8859-1 and Shift JIS.

## How it was checked

- **298 photos** out of the tests of zxing-cpp, a C++ library known for reading well: 279 are read right here, and 294 by zxing-cpp 3.2.3, which gave a wrong number for three of the others.
- **25 more photos** in the same folders, most of them not sharp, are read here and not by zxing-cpp.
- **Nothing was read wrong** in any of them, and nothing was found in 46 pictures without a code.
- **300 random codes** of all kinds made here are read by zxing-cpp, every one.
- **60 codes with parts of them mixed up** give the right text or none.
- **Speed**, in processor time on one laptop that was not idle: a photo of a QR code takes about 11 ms, a picture without a code 40 ms. zxing-cpp needs about a fifth of that.
- The tests passed on ARM and Intel processors.
- **Not tried:** a camera of a phone, and a scanner in a shop.
