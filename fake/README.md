# fake

Made-up people, places, texts, times and pictures for tests and demos. The same seed always gives the same things.

```sh
suraes add fake                 # writes fake = "0.1" in suraes.toml
```

```suraes
import pkg.fake

@derive(Json)
struct Customer {
    id: Int
    name: String
    email: String
    phone: String?
    city: String
    joinedAt: Double
}

let d = fake.data(seed: 7)
let customers: [Customer] = d.many(20)?
// 1 Hugo Hassan, Phoenix, hugo.hassan@example.com …
```

## Your structs

`d.make()` fills one struct and `d.many(20)` a list of them. Each field gets what its name says:

- `id` counts from 1; an `id` that is text is a UUID.
- `firstName`, `name`, `email` and `username` of one struct are of one person. No e-mail address comes twice.
- `city`, `postcode` and `country` belong together.
- `updatedAt` is never before `createdAt`, and `dueAt` is still to come. As a number a time is in seconds since 1970,
  as text it is in ISO 8601.
- `name` in a struct with a `price`, a `sku` or a `stock` is the name of a thing.
- An optional field is `nil` about once in five times. A field with a default keeps it, unless its name is known here.
- Lists get one to three items, enums one of their cases.

A name that says nothing gets a word or a number from 0 to 100. Which `customerId` is really there only you know: set it
after.

## One at a time

| | |
|---|---|
| People | `person()`, `name()`, `email()`, `phone()`, `company()`, `birthday()` |
| Places | `address()`, `city()` |
| Texts | `word()`, `title()`, `sentence()`, `paragraph()`, `text(paragraphs: 3)`, `product()` |
| Numbers | `whole(1, 6)`, `number(0.0, 1.0)`, `chance(0.1)`, `digits(4)`, `letters(2)`, `uuid()` |
| Choices | `one(list)`, `some(list, 3)` |
| Times | `past(days: 30.0)`, `soon(days: 30.0)`, `between(a, b)` |
| Pictures | `picture(width: 320, height: 200)` as PNG, `avatar(name)` as SVG |

`fake.data(language: .indonesian)` has names, places and texts of Indonesia.

## Good to know

- Times count from the present. Give `now:` when a test compares them.
- E-mail addresses are at example.com and phone numbers are among those kept free for films (+1 … 555 0100 to 0199), in
  both languages, so a demo never writes to or rings a stranger. A name can by chance be that of a real person.
- One `Data` is for one task. Give each task its own, with its own seed.
- `uuid()` can be guessed: not for keys or passwords.
- A new version of this package may give other things for the same seed.
