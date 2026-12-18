-- POST /echo with a ~60 byte JSON body
wrk.method = "POST"
wrk.body = '{"id":123456,"name":"benchmark user with a name of some length"}'
wrk.headers["Content-Type"] = "application/json"
