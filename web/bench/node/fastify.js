'use strict'
const fastify = require('fastify')({ logger: false })
const JSON_T = 'application/json'
fastify.get('/plaintext', (req, reply) => reply.type('text/plain; charset=utf-8').send('Hello, World!'))
fastify.get('/json', (req, reply) => reply.type(JSON_T).send('{"message":"Hello, World!"}'))
fastify.get('/users/:id', (req, reply) => {
  const id = parseInt(req.params.id, 10)
  reply.type(JSON_T).send(JSON.stringify({ id: Number.isNaN(id) ? 0 : id, name: 'user' }))
})
fastify.post('/echo', (req, reply) => {
  const u = req.body
  reply.type(JSON_T).send(JSON.stringify({ id: u.id, name: u.name }))
})
const [host, port] = (process.env.ADDR || '127.0.0.1:8080').split(':')
fastify.listen({ host, port: Number(port), backlog: 1024 })
