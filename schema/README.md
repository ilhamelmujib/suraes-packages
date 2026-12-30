# schema

Whether a JSON document is as its [JSON Schema](https://json-schema.org) says, and what is wrong where. For schemas that come
from elsewhere: the forms of a partner, the settings of a tool, a description of an API.

```sh
suraes add schema               # writes schema = "0.1" in suraes.toml
```

```suraes
import pkg.schema

let order = schema.read(fs.readText("order.schema.json")?)?

for f in order.checkText(body) { print(f) }
// id: must be a whole number, not a text
// items[1].price: must be at least 0
// pay.number: must match `^\d{16}$`
// note: is not allowed
```

A fault has its `path`, its `message` and the `rule` of the schema, such as `minimum`, for words of your own. `check` takes a
`json.Value`, and `isValid` only says yes or no, which is quicker. A schema is read once and checks as many documents as you
like, from several tasks too.

Where one of several forms is allowed (`oneOf`, `anyOf`), you are told what the nearest one lacks, not the faults of all.

For your own structs you need none of this: `json.decode[Order](body)` checks them, and
[`validate`](../validate) has the rules beyond the type. `json.schema[Order]()` writes the schema that others may want.

## A schema that is none

A mistake in a schema is an error when it is read, not a rule that is quietly left out:
`/properties/a/minimum: must be a number, not a text`.

## Schemas that refer to others

```suraes
let s = schema.read(text, others: ["https://example.com/address.json": addressText])?
```

Nothing is fetched. One that is missing is an error with its address.

## Formats

`"format": "email"` is checked, and so are `date`, `time`, `date-time`, `duration`, `hostname`, `ipv4`, `ipv6`, `uri`,
`uri-reference`, `iri`, `iri-reference`, `uri-template`, `uuid`, `json-pointer`, `relative-json-pointer`, `regex` and
`idn-email`. Others are taken as notes. The standard takes all of them as notes unless asked: `formats: false` does that.

## Which schemas

JSON Schema 2020-12, 2019-09, draft-07 and draft-06, as `$schema` says; without it, 2020-12. Of the
[official tests](https://github.com/json-schema-org/JSON-Schema-Test-Suite) of 29 December 2026 it passes all required ones that are not about
formats; of those about formats, all but names of computers in other scripts (`xn--…`, `idn-hostname`) and a few signs in
`iri`.

[examples/order.sur](examples/order.sur) checks an order.

## What it does not do

- Make structs out of a schema.
- Draft 4, which OpenAPI 3.0 builds on. (OpenAPI 3.1 has 2020-12.)
- Tell apart numbers that differ after the 16th digit.
- Use a pattern that looks ahead or behind (`(?=…)`): such a schema is an error when it is read.
- Look inside a text with `contentMediaType`.
