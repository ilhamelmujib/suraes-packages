// Go's image/png and image/jpeg (and x/image/draw for resizing) on the workloads of ../README.md.
package main

import (
	"bytes"
	"fmt"
	"image"
	"image/draw"
	"image/jpeg"
	"image/png"
	"os"
	"time"

	xdraw "golang.org/x/image/draw"
)

var dir = func() string {
	if d := os.Getenv("IMG_DATA"); d != "" {
		return d + "/"
	}
	return "data/"
}()
var only = os.Getenv("ONLY")

func want(n string) bool { return only == "" || only == n }

func rd(name string) []byte {
	b, err := os.ReadFile(dir + name)
	if err != nil {
		panic(err)
	}
	return b
}

func bench(name string, n int, f func() int) {
	best := 1e18
	out := 0
	for i := 0; i < n; i++ {
		t := time.Now()
		out = f()
		if d := float64(time.Since(t).Microseconds()) / 1000; d < best {
			best = d
		}
	}
	fmt.Printf("%s %.2f %d\n", name, best, out)
}

func decodeAny(b []byte) image.Image {
	img, _, err := image.Decode(bytes.NewReader(b))
	if err != nil {
		panic(err)
	}
	return img
}

func rgba(img image.Image) *image.RGBA {
	r := image.NewRGBA(img.Bounds())
	draw.Draw(r, r.Bounds(), img, img.Bounds().Min, draw.Src)
	return r
}

func main() {
	for _, c := range []struct {
		name, file string
		n          int
	}{
		{"png_decode_photo1080", "photo1080.png", 7}, {"png_decode_photo4k", "photo4k.png", 5},
		{"png_decode_screen1080", "screen1080.png", 7}, {"png_decode_screen4k", "screen4k.png", 5},
		{"jpeg_decode_photo1080", "photo1080.jpg", 7}, {"jpeg_decode_photo4k", "photo4k.jpg", 5},
		{"jpeg_decode_photo1080_444", "photo1080_q75_444.jpg", 7}, {"jpeg_decode_screen1080", "screen1080.jpg", 7},
	} {
		if want(c.name) {
			b := rd(c.file)
			// (a JPEG comes out as YCbCr; it is converted to RGBA like the others are RGB)
			bench(c.name, c.n, func() int { return rgba(decodeAny(b)).Bounds().Dx() })
		}
	}
	for _, c := range []struct{ name, file string }{{"png_encode_photo1080", "photo1080.png"}, {"png_encode_photo4k", "photo4k.png"}, {"png_encode_screen1080", "screen1080.png"}} {
		if want(c.name) {
			img := rgba(decodeAny(rd(c.file)))
			enc := png.Encoder{CompressionLevel: png.DefaultCompression}
			bench(c.name, 3, func() int { var o bytes.Buffer; enc.Encode(&o, img); return o.Len() })
		}
	}
	for _, c := range []struct{ name, file string }{{"jpeg_encode_photo1080", "photo1080.png"}, {"jpeg_encode_photo4k", "photo4k.png"}} {
		if want(c.name) {
			img := rgba(decodeAny(rd(c.file)))
			bench(c.name, 5, func() int { var o bytes.Buffer; jpeg.Encode(&o, img, &jpeg.Options{Quality: 90}); return o.Len() })
		}
	}
	if want("resize_4k_thumb") {
		img := rgba(decodeAny(rd("photo4k.png")))
		bench("resize_4k_thumb", 5, func() int {
			dst := image.NewRGBA(image.Rect(0, 0, 256, 144))
			xdraw.CatmullRom.Scale(dst, dst.Bounds(), img, img.Bounds(), xdraw.Src, nil)
			return dst.Bounds().Dx()
		})
	}
	if want("totensor_224") {
		img := rgba(decodeAny(rd("thumb224.png")))
		mean := [3]float32{0.485, 0.456, 0.406}
		std := [3]float32{0.229, 0.224, 0.225}
		bench("totensor_224", 9, func() int {
			w, h := img.Bounds().Dx(), img.Bounds().Dy()
			out := make([]float32, 3*w*h)
			for y := 0; y < h; y++ {
				for x := 0; x < w; x++ {
					p := img.Pix[y*img.Stride+x*4:]
					for c := 0; c < 3; c++ {
						out[c*w*h+y*w+x] = (float32(p[c])/255.0 - mean[c]) / std[c]
					}
				}
			}
			return h + int(out[0])*0
		})
	}
	if want("startup") {
		t := time.Now()
		img := decodeAny(rd("kodim23.png"))
		fmt.Printf("startup %.2f %d\n", float64(time.Since(t).Microseconds())/1000, img.Bounds().Dx()%2)
	}
}
