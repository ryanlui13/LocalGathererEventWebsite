# Microservice
This group added a user service in place of part of the existing application. It takes over the account handling and password hashing that were previously part of the main app, and provides sign-up, login, viewing and editing profiles, and password changes. The updated Layers diagram in architecture.md shows how it fits into the application.


*Decisions*.
A separate PostgreSQL database for the service, because a microservice must own its data
Using synchronous HTTP calls, because user need a immediately result.
Using BCrypt for password, because it provide a hash algorithm designed for password, without store the actual passowrd.
Using C#, because ASP.Net Core is among the faster web framework, and provide strong framework support on routing and JSON handling. 
Using AWS to host. It containerized and the AWS host the docker, and using docker to run the microservice.


## Design

The service provides endpoints for sign-up, login, profiles and password changes. The Profiles in the database store public information such as the display name and introduction. The UserCredential contains the password logic. Its constructor hashes the password with BCrypt, MatchPassword verifies a login attempt against the stored hash, and ChangePassword replaces the hash only after the current password is verified. Those sensitive information, the email and password hash, is stored only in the Credentials tables. It is used internally by the microservice to check logins and change passwords, and no endpoint returns it, so other parts of the application never see it.

```mermaid
erDiagram
    Credentials ||--|| Profiles : "has one"
Credentials {
    int UserID PK "auto-generated (identity)"
    string Email UK "unique, lowercase"
    string PasswordHash "BCrypt hash"
}

Profiles {
    int UserID PK "copied from Credentials.UserID"
    string DisplayName
    string Introduction "nullable"
}
```
## API

**Base URL:** `http://18.220.210.24:8000/api`

Requests go to the FastAPI gateway, which forwards them to the user service. The
paths below are shown as the gateway exposes them, for example `POST /api/signup`.
The user service itself uses the same paths without the `/api` prefix.

All requests and responses use JSON. Requests with a body must include the header
`Content-Type: application/json`.

### POST /signup

Creates a new user account and a matching profile.

**Request body**

| Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | Yes | Must contain `@`. Stored in lowercase. |
| `password` | string | Yes | At least 8 characters. |
| `displayName` | string | Yes | The name shown on the user's profile. |

**Responses**

| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Account created | `{"userID": 1}` |
| `400 Bad Request` | Invalid email or password too short | `"Invalid email."` |
| `409 Conflict` | Email already registered | `"Email already registered."` |

**Example**

```bash
curl -i -X POST http://18.220.210.24:8000/api/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"adrian@test.com","password":"password123","displayName":"Adrian"}'
```

###  POST /login

Verify the user's email and password

**Request body**
 Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | Yes | Email must be associated with the account |
| `password` | string | Yes | Verify plaintext password against password hashed |

**Responses**

| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Account created | `{"userID": 1}` |
| `401 Unauthorized` | Email doesn't exist in database or wrong password | `""` |

```bash
curl -i -X POST http://18.220.210.24:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"email":"adrian@test.com","password":"password123"}'
```

### GET /profiles/{userId}

Get the user's profile.

**Request body**
No request body.

**Responses**
| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Profile found | `{"userID": 1, "displayName": "Adrian", "introduction": "Hello"}` |
| `404 Not Found` | Porfile doesn't exist | `"No such profile exists."` |

```bash
curl -i http://18.220.210.24:8000/api/profiles/1
```

### POST /change-password
Change user's password after verifying the current password. 

**Request Body**
 Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | Yes | Email of the account being updated |
| `oldPassword` | string | Yes | User's current password. verify they own the account | 
|`newPassword` | string | Yes | New password must be at least 8 characters long. |

**Responses**

| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Password was changed | `` |
| `400 Bad Request` | New password is too short or oldPassword doesn't match the user's oldPassword hash | `"Old Password is wrong."` |
| `404 Not Found` | No account exists with this email| `"No account with that email."`|

```bash
curl -i -X POST http://18.220.210.24:8000/api/change-password \
  -H "Content-Type: application/json" \
  -d '{"email":"adrian@test.com","oldPassword":"password123","newPassword":"newsecurepassword123"}'
```

### PUT /profiles/{userId}

Update the display name and/or change the user introduction. 

**Request Body**

 Field | Type | Required | Description |
|---|---|---|---|
| `displayName` | string | No | Update the display name for user profile.|
| `introduction` | string | No | Update user introduction for profile. |

**Responses**
| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Profile is updated. | `` |
| `404 Not Found` | Return if no profile exists for userID | `"No such profile exists."` |

```bash
curl -i -X PUT http://18.220.210.24:8000/api/profiles/1 \
  -H "Content-Type: application/json" \
  -d '{"displayName":"Adrian R","introduction":"Hello"}'
```

### POST /events/{userId}

Creates an event for a user after **re-authenticating** them. The user must send
their password again; it is checked against the stored BCrypt hash before
anything is saved. This is the security feature described in
`security-privacy.md`.

**Request body**

| Field | Type | Required | Description |
|---|---|---|---|
| `title` | string | Yes | Event title. |
| `date` | string | Yes | Event date, for example `2026-12-01`. |
| `time` | string | Yes | Event time, for example `18:00`. |
| `zipCode` | string | Yes | Zip code of the event. |
| `capacity` | integer | Yes | Number of people the event holds. |
| `description` | string | Yes | What attendees should expect. |
| `password` | string | Yes | The signed-in user's current password. |

**Responses**

| Status | Meaning | Example body |
|---|---|---|
| `200 OK` | Event created | `{"message": "Event created successfully!", "eventId": 1}` |
| `400 Bad Request` | Title is missing | `"Event title is required."` |
| `401 Unauthorized` | Password is wrong or missing | `"Incorrect password. Please re-enter your password."` |
| `404 Not Found` | No user with this id | `"User not found."` |
| `503 Service Unavailable` | The gateway could not reach the user service | `{"detail": "User service unavailable: ConnectError"}` |

```bash
curl -i -X POST http://18.220.210.24:8000/api/events/1 \
  -H "Content-Type: application/json" \
  -d '{"title":"Hike","date":"2026-12-01","time":"18:00","zipCode":"11111","capacity":20,"description":"Easy trail","password":"password123"}'
```

## Characteristics

It only handles user account information, password, and profiles. It uses its own PostgreSQL database to store profiles and passwords that it separates from the main app’s database, and no other part reads it directly. Also it is independently deployed, while it owns its folder, dockerfile and compose file, and can be rebuilt without affecting the main application or other services. The service uses C# and PostgreSQL while the main app uses Python and different databases, and they still work together because they communicate through JSON. Finally the only thing the main system needs to know is the API to send structured information to the microservice.

## Data Consistency

Inside the service, Sign-up writes one credential row and one profile row. Profiles save publicly accessible information, while credentials save sensitive information to identify a user. The UserID is the primary key in both entities and the primary key link between it. In the Password updates process, the old password is checked before the hash changes, and only one SaveChangesAsync updates the change. . The unique index on Email, together with lowercasing, prevents duplicate accounts. No other service shares this database, so no distributed transaction mechanism is needed. Other services hold only the UserID and ask this service for details

## How It Is Called
The browser calls the Python gateway (`programPath.py`), and the gateway calls
the microservice synchronously over HTTP using the `httpx` library. It is
synchronous because the caller needs the result, such as whether a login
succeeded, before it can continue.

Because the caller is waiting, the gateway uses a timeout so a crashed or slow
service cannot make it wait forever. Each call has a 5-second timeout and up to
3 attempts, with a delay of 0.5 seconds that grows with each attempt. Connection
failures are retried for every method, because the request never reached the
service. A read timeout is retried only for GET requests. A slow POST is never
sent twice, so an account or an event cannot be created twice by a retry. If
the service cannot be reached, the gateway returns `503 Service Unavailable`
instead of crashing, and the page tells the user that the backend could not be
reached.
