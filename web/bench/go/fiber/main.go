package main

import (
	"encoding/json"
	"os"
	"strconv"

	"github.com/gofiber/fiber/v2"
)

type User struct {
	ID   int64  `json:"id"`
	Name string `json:"name"`
}

func main() {
	addr := os.Getenv("ADDR")
	if addr == "" {
		addr = "127.0.0.1:8080"
	}
	app := fiber.New(fiber.Config{DisableStartupMessage: true})
	app.Get("/plaintext", func(c *fiber.Ctx) error {
		c.Set("Content-Type", "text/plain; charset=utf-8")
		return c.SendString("Hello, World!")
	})
	app.Get("/json", func(c *fiber.Ctx) error {
		c.Set("Content-Type", "application/json")
		return c.SendString(`{"message":"Hello, World!"}`)
	})
	app.Get("/users/:id", func(c *fiber.Ctx) error {
		id, _ := strconv.ParseInt(c.Params("id"), 10, 64)
		b, _ := json.Marshal(User{ID: id, Name: "user"})
		c.Set("Content-Type", "application/json")
		return c.Send(b)
	})
	app.Post("/echo", func(c *fiber.Ctx) error {
		var u User
		if err := json.Unmarshal(c.Body(), &u); err != nil {
			return c.SendStatus(400)
		}
		b, _ := json.Marshal(u)
		c.Set("Content-Type", "application/json")
		return c.Send(b)
	})
	if err := app.Listen(addr); err != nil {
		panic(err)
	}
}
