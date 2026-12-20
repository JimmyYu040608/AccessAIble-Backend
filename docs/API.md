# API

Every successful response is JSON, except `DELETE /tasks/{taskId}`, which returns an empty body, and `GET /tasks/{taskId}/report/images/{imageId}`, which returns the image file. `POST /tasks` reads a `multipart/form-data` body. The other routes read neither a body nor a query.

This file is the contract: paths, status codes, and bodies.

Every route is public. A caller that knows a `taskId` can poll, cancel, and read that task and its report. There is no auth header. There is no route that lists every task or every report.

Browser calls are allowed from `http://localhost:5173` and `http://127.0.0.1:5173`. Those responses include `Access-Control-Allow-Origin` for that origin and `Access-Control-Allow-Credentials: true`. Every response includes `Vary: Origin`.

A route error is JSON `{ "detail": ... }`. `detail` is a string on 400 and 404, and an array of validation objects on 422. An error that escapes a route is answered with 500 and the plain-text body `Internal Server Error`.

A created task stays `queued`. Report and image files appear only after those files have been written for that task.

---

## GET /health

Public. No body. Reports that the server is up.

### 200

| Field | Type | Value |
|-------|------|-------|
| `status` | string | `"ok"` |

```json
{ "status": "ok" }
```

---

## POST /tasks

Public. Body is multipart form fields. Creates one task and returns its `taskId`. The new task is `queued`. Unknown form keys are ignored. `taskId` is 32 lowercase hex characters.

### Body

| Field | Type | Rule |
|-------|------|------|
| `url` | string | Required. Trimmed. Whitespace-only is 400. Rejected when the host is `localhost`, a name ending in `.localhost`, or a loopback, private, link-local, unspecified, or IPv4 `0.0.0.0/8` address. A missing scheme is treated as `https` for that host check. The stored value is the trimmed string as sent |
| `expectedUserFlow` | string | Required. Trimmed. Whitespace-only is 400 |
| `fields` | string | Optional. Default `[]`. JSON text whose value is a list. The list items are stored as given |
| `optionalWorkflow` | string | Optional. Default `""`. Stored trimmed |
| `reportLanguage` | string | Required. `en` or `zh-Hant` |
| `warningAcknowledged` | string | Optional. Default `"false"`. Must be the string `true` |
| `files` | file | Optional. May be sent more than once. A part with an empty filename is skipped. The stored name is the last path segment of the uploaded filename |

### 200

| Field | Type |
|-------|------|
| `taskId` | string |

```json
{ "taskId": "7c9e6679742540de944be07fc1f90ae7" }
```

### Errors

| Status | Body | When |
|--------|------|------|
| 400 | `{ "detail": "Warning acknowledgment is required" }` | `warningAcknowledged` is omitted or is any value other than `true` |
| 400 | `{ "detail": "URL and expected user flow are required" }` | `url` or `expectedUserFlow` is only whitespace |
| 400 | `{ "detail": "Report language must be en or zh-Hant" }` | `reportLanguage` is present and is not `en` or `zh-Hant` |
| 400 | `{ "detail": "Local or private URLs are not allowed" }` | `url` is a local or private address under the rule above |
| 400 | `{ "detail": "fields must be JSON" }` | `fields` is not valid JSON |
| 400 | `{ "detail": "fields must be a list" }` | `fields` is JSON and is not a list |
| 422 | `{ "detail": [ { "type": "missing", "loc": ["body", "url"], "msg": "Field required", "input": null } ] }` | `url`, `expectedUserFlow`, or `reportLanguage` is missing or empty. `loc` names the missing field. Several missing fields produce several objects |

---

## GET /tasks/{taskId}

Public. No body. Returns the stored task for one `taskId`. `taskId` is the value from `POST /tasks`.

### 200

| Field | Type |
|-------|------|
| `taskId` | string |
| `url` | string |
| `expectedUserFlow` | string |
| `fields` | array |
| `optionalWorkflow` | string |
| `reportLanguage` | string |
| `warningAcknowledged` | boolean |
| `files` | array of strings |
| `state` | string |
| `tasksAhead` | integer |
| `round` | string |
| `viewport` | string |
| `statusLine` | string |

The request fields are the values stored at create. `warningAcknowledged` is `true`. `files` is the list of stored upload names. Create writes `state` as `queued`, `tasksAhead` as the number of tasks already `queued` or `running`, `round` and `viewport` as `""`, and `statusLine` as `"The task is waiting."`. GET returns those stored status values with the request fields. `state` is `queued`, `running`, or `finished`. `round` is `predefined`, `expected_user_flow`, `optional`, `freestyle`, or `""`. `viewport` is `desktop-chromium`, `desktop-webkit`, `phone-chromium`, `phone-webkit`, or `""`.

```json
{
  "taskId": "7c9e6679742540de944be07fc1f90ae7",
  "url": "https://example.com/apply",
  "expectedUserFlow": "Open the form and submit.",
  "fields": [],
  "optionalWorkflow": "",
  "reportLanguage": "en",
  "warningAcknowledged": true,
  "files": [],
  "state": "queued",
  "tasksAhead": 0,
  "round": "",
  "viewport": "",
  "statusLine": "The task is waiting."
}
```

### Errors

| Status | Body | When |
|--------|------|------|
| 404 | `{ "detail": "Task not found" }` | No task is stored for this `taskId`, including after cancel, or `taskId` is empty, `.`, `..`, or contains `/` or `\` |

---

## DELETE /tasks/{taskId}

Public. No body. Deletes the task, including uploads and any partial report. After success, the other task routes return 404 for this `taskId`. A second delete is 404.

### 204

The body is empty.

### Errors

| Status | Body | When |
|--------|------|------|
| 404 | `{ "detail": "Task not found" }` | No task folder exists for this `taskId`, or `taskId` fails the path rule on `GET /tasks/{taskId}` |

---

## GET /tasks/{taskId}/report

Public. No body. Returns the stored report object for one task. The user does not create a report.

### 200

The body is one JSON object. The field list is not frozen. When `images` is an array of strings, each string is an `imageId` for `GET /tasks/{taskId}/report/images/{imageId}`.

```json
{
  "images": ["shot.png"]
}
```

### Errors

| Status | Body | When |
|--------|------|------|
| 404 | `{ "detail": "Task not found" }` | No task is stored for this `taskId`, or `taskId` fails the path rule on `GET /tasks/{taskId}` |
| 404 | `{ "detail": "Report not found" }` | The task exists, and the report object has not been written |

---

## GET /tasks/{taskId}/report/images/{imageId}

Public. No body. Returns one report image. `imageId` is a filename named by the report object.

### 200

The body is the file. `Content-Type` follows the file name, for example `image/png`.

### Errors

| Status | Body | When |
|--------|------|------|
| 404 | `{ "detail": "Task not found" }` | No task is stored for this `taskId`, or `taskId` fails the path rule on `GET /tasks/{taskId}` |
| 404 | `{ "detail": "Image not found" }` | The task exists, and `imageId` is empty, `.`, `..`, or contains `/` or `\`, the image folder is missing, or that file is missing |
