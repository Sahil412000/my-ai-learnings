# 1. HTTP and REST Basics

Part of [FastAPI + PostgreSQL CRUD](resource.md).

Before FastAPI: what a web API actually is.

## Client and server

```text
client (browser, curl, another app)                 server (our FastAPI app)
        |  ---- HTTP request:  POST /tasks {json} --->  |
        |                                               |  talks to PostgreSQL
        |  <--- HTTP response: 201 {json} ------------  |
```

The **client** sends a request. The **server** does something (usually reads or writes a database) and sends back a response. Our FastAPI app is the server.

## A request has

| Part | Example | Notes |
|---|---|---|
| Method | `POST` | what to do |
| Path | `/tasks/5` | which resource |
| Query parameters | `?done=true&limit=10` | options, mostly for filtering and paging |
| Headers | `Content-Type: application/json` | metadata, auth tokens |
| Body | `{"title": "Buy milk"}` | data sent with POST, PUT, PATCH |

## A response has

| Part | Example |
|---|---|
| Status code | `201` |
| Headers | `Content-Type: application/json` |
| Body | `{"id": 5, "title": "Buy milk", ...}` |

## CRUD maps to HTTP methods

CRUD = **C**reate, **R**ead, **U**pdate, **D**elete: the four things you do to stored data.

| CRUD | HTTP method | Path | SQL | Success status |
|---|---|---|---|---|
| Create | `POST` | `/tasks` | `INSERT` | 201 Created |
| Read (list) | `GET` | `/tasks` | `SELECT` | 200 OK |
| Read (one) | `GET` | `/tasks/5` | `SELECT ... WHERE id = 5` | 200 OK |
| Update (partial) | `PATCH` | `/tasks/5` | `UPDATE` | 200 OK |
| Update (replace) | `PUT` | `/tasks/5` | `UPDATE` | 200 OK |
| Delete | `DELETE` | `/tasks/5` | `DELETE` | 204 No Content |

**PATCH vs PUT:** `PATCH` changes only the fields you send. `PUT` replaces the whole thing, so you send every field. Our project uses `PATCH`.

## REST conventions

REST is a style for designing these URLs:

- Paths are **nouns**, plural: `/tasks`, `/tasks/5`. Not `/getTask?id=5` or `/createTask`.
- The **method** says the action.
- Related resources nest: `/projects/3/tasks`.
- Bodies are JSON.

## Status codes you need

| Code | Meaning | When our API returns it |
|---|---|---|
| 200 OK | success, with a body | GET, PATCH |
| 201 Created | something was created | POST |
| 204 No Content | success, no body | DELETE |
| 400 Bad Request | request makes no sense | |
| 401 Unauthorized | not logged in / no valid key | (no auth in this project) |
| 403 Forbidden | logged in, but not allowed | |
| 404 Not Found | that id doesn't exist | `GET /tasks/999` |
| 422 Unprocessable Content | body or parameters failed validation | `{"title": ""}`, `/tasks/abc` |
| 500 Internal Server Error | a bug or crash on the server | |

Rule of thumb: **2xx** you succeeded, **4xx** the client made a mistake, **5xx** the server did.

## Idempotent and safe

- **Safe:** doesn't change data. `GET`.
- **Idempotent:** doing it twice has the same effect as once. `GET`, `PUT`, `PATCH` (usually), `DELETE`. Not `POST`: two POSTs create two tasks.

This matters for retries: retrying a `GET` or `DELETE` is harmless; retrying a `POST` may duplicate data.

## Trying requests with curl

```bash
curl http://127.0.0.1:8000/tasks                                   # GET
curl -X POST http://127.0.0.1:8000/tasks \
     -H "Content-Type: application/json" \
     -d '{"title": "Buy milk"}'                                     # POST with a JSON body
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
     -H "Content-Type: application/json" -d '{"done": true}'
curl -X DELETE http://127.0.0.1:8000/tasks/1
curl -i http://127.0.0.1:8000/tasks/999                             # -i also shows status and headers
```

FastAPI also gives you a clickable page for this at `/docs` ([note 2](02-fastapi-basics.md)).

## Why this matters for AI work

LLM APIs are HTTP APIs, and the apps you build around them (chatbots, RAG services, agent backends) are usually served as HTTP APIs too, very often with FastAPI.
