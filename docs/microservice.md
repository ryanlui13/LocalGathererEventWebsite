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

**Base URL:** `http://18.220.210.24:8080`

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
curl -i -X POST http://18.220.210.24:8080/signup \
  -H "Content-Type: application/json" \
  -d '{"email":"adrian@test.com","password":"password123","displayName":"Adrian"}'
```

## Characteristics

It only handles user account information, password, and profiles. It uses its own PostgreSQL database to store profiles and passwords that it separates from the main app’s database, and no other part reads it directly. Also it is independently deployed, while it owns its folder, dockerfile and compose file, and can be rebuilt without affecting the main application or other services. The service uses C# and PostgreSQL while the main app uses Python and different databases, and they still work together because they communicate through JSON. Finally the only thing the main system needs to know is the API to send structured information to the microservice.

## Data Consistency

Inside the service, Sign-up writes one credential row and one profile row. Profiles save publicly accessible information, while credentials save sensitive information to identify a user. The UserID is the primary key in both entities and the primary key link between it. In the Password updates process, the old password is checked before the hash changes, and only one SaveChangesAsync updates the change. . The unique index on Email, together with lowercasing, prevents duplicate accounts. No other service shares this database, so no distributed transaction mechanism is needed. Other services hold only the UserID and ask this service for details

## How It Is Called
The Python backend will call the microservice synchronously over HTTP using the requests library. Because the backend needs the result, such as whether the login succeeded, before it can continue, it is synchronous. And we need a timeout implementation, because the caller is waiting for the result. If the microservice crashes, it will affect the main system to wait indefinitely.  While the python back-end integration is not yet implemented, our planned design uses a 3-second connect timeout and a 5-second read timeout. If a timeout or connection error occurs, the backend will catch the exception instead of crashing, and show the user a message that the service is temporarily unavailable. It does not cancel the request itself, so if the user wants to make a change again, it might say the operation has completed already. Also only GET requests, such as retrieving a profile, will be retried, up to three times with an increasing delay between attempts.
