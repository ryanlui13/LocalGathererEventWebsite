# Architecture

Models here are **diagrams-as-code**, kept in this repository and reviewed like
code, rather than as standalone UML documents. Mermaid renders directly on
GitHub, so a diagram in this file stays readable without any tooling. Flowchart
syntax, including `subgraph` for layers, is documented at
<https://mermaid.js.org/syntax/flowchart.html>.

## Layers

LocalGather is split into layers, each owning one concern. The browser shows the
pages. The UI pages call a **FastAPI gateway** (`programPath.py`) with JSON over
HTTP. The gateway is the only thing the pages talk to for account and event data.
It forwards each request to the **C# user service**, which owns the PostgreSQL
database, and it adds CORS, a timeout and retries so a slow or restarted service
does not hang the pages. Event creation goes through this path and is protected
by re-authentication: the user service checks the password against the stored
BCrypt hash before saving (see `security-privacy.md`).

```mermaid
graph TD
    subgraph Browser UI
        browser[Web Browser]
    end
    subgraph UI Management
        account[Account Page]
        addEvent[Add Events Page]
        index[Index - Main Page]
        createCommunity[Create Community Page]
    end
    subgraph Configuration Services
        dbPath[DB File Path]
        nycAPI[NYC Open Data API]
        mapsAPI[Google Maps API]
        sendGrid[SendGrid - Password Recovery Emails]
    end
    subgraph App Services
        recommend[Recommendation - Ranking by Interest]
        hashing[Password Recovery]
        dbCommunication[Database Communication: JS - DB - Heap Rank]
    end
    subgraph API Gateway
        gateway[FastAPI Gateway - routes /api, CORS, timeout and retry]
    end
    subgraph Integrated Services
        userService[User Service - ASP.NET Core: sign-up, login, profiles, password hashing, events with re-authentication]
        userDB[(User Service PostgreSQL - Credentials, Profiles, Events)]
        communityService[Community Service - ASP.NET Core: groups, membership, messages]
        communityDB[(Community Service PostgreSQL - Groups, GroupMembers, Messages)]
    end
    subgraph Shared Infrastructure
        seed[(Seed Database File - Dataset)]
    end

    browser --> account
    browser --> addEvent
    browser --> index
    browser --> createCommunity

    account -->|HTTP + JSON| gateway
    addEvent -->|HTTP + JSON, password re-entered| gateway
    createCommunity -.->|HTTP + JSON - planned| gateway

    gateway -->|HTTP + JSON| userService
    gateway -.->|HTTP + JSON, X-User-Id header - planned| communityService

    userService --> userDB
    communityService --> communityDB
    communityDB -.->|stores UserID only, no foreign key| userDB

    account --> hashing
    addEvent --> dbCommunication
    index --> recommend
    recommend --> mapsAPI
    hashing --> sendGrid
    dbCommunication --> dbPath
    dbCommunication --> nycAPI
    dbPath --> seed
```

## Qualities

The main nonfunctional qualities currently identified for LocalGather are:

### Security
LocalGather should protect user account information and browser-to-server communication.

Current security considerations include:
- Passwords are hashed before being stored in the database.
- Password recovery uses secure, time-limited reset tokens.
- HTTPS/TLS is used for browser-to-server traffic.
- Parameterized SQL queries, such as through SQLAlchemy, are used to reduce SQL injection risk.
- User input is escaped in the React frontend to reduce cross-site scripting risk.

### Performance
LocalGather should return event search and recommendation results quickly.

Current performance considerations include:
- Frequently filtered database columns such as `zip_code`, `event_date`, and `hobby_id` should be indexed.
- FastAPI asynchronous endpoints should be used so concurrent requests can be handled efficiently.
- Frequently requested data may be cached if the number of users grows.

### Accessibility 
LocalGather should present its capabilities in an intuitive manner that is easy for anyone to comprehend.

Current accessibility considerations include:
- Front End UI features that presents attendable events and additional information in an organized manner.
- Separate webpages that allow for a user to RSVP for events and alter their personal information.
- Filter individuals with similar interests as a user to promote community and engagement. 

### Maintainability / Product Lifetime
The project should be easy to update as features or infrastructure change.

Current considerations include:
- FastAPI and JavaScript are being used as the web architecture.
- SQLAlchemy is used so a local SQLite database can later be moved to a full cloud SQL database without rewriting the application logic.
- Data-loading and cleaning helpers using Pandas can be reused across datasets.
- Ranking logic can be reused across recommendation features.

### Compatibility
The system should work with common software and standard data formats.

Current considerations include:
- The web application should work across major browsers and operating systems.
- REST API endpoints return JSON, which allows integration with services such as Google Maps.
- The data pipeline accepts standard CSV files so new datasets can be processed without changing the database schema.

## Decisions

Decisions worth remembering, and what we rejected. Rows are grouped by when they
were made; the most recent ones cover the gateway, re-authentication and
deployment.

| Decision | Alternatives considered | Why this one |
| --- | --- | --- |
| Use Single-Factor JWT authentication w/ password hashing and standard username/password login.|  Mandatory MFA with a limited session time. | Avoid forcing users to go through multi-factor verification when signing in. Users can sign up quickly. It's efficient to use so more people will still use our website. |
| Clean and store all data being used for our project locally in SQL database tables. | Fetch live data from live API's every time a user makes a request.  | Minimize API latency and have reliable system avaliability. |
| Keep entire database under 10 MB | Run a standalone database server in cloud | minimize storage overhead and eliminate cloud database hosting expenses. |
|Use heaps to provide personalized user recommendations. | Use deep learning models like pytorch to provide recommendations. | Reduce complexity and memory overhead. |
| Put a FastAPI gateway between the pages and the user service. | Let the browser call the C# service directly. | One address for the pages, a single place for CORS, timeouts and retries, and the C# service port can stay closed to the public. |
| Re-authenticate with the account password before creating an event, checked in the user service. | Check it only in the browser; require two-factor authentication on every action; do nothing and rely on the signed-in session. | A browser-only check can be bypassed, and two-factor is too heavy for one action. A server check against the BCrypt hash is small, uses what already exists, and rejects wrong passwords with a 401. |
| Ask for the password with the browser's `prompt()`. | A masked password field in a custom dialog. | Fastest to build and test for this assignment. We accept that it shows the typed password and list it under Limitations. |
| Build the gateway address from `window.location.hostname` plus port 8000. | Hardcode `127.0.0.1`, or edit a setting for each environment. | The same code works on a laptop and on the AWS server with no edit, which removed a manual step from deployment. |
| Retry only connection failures, and read timeouts only for GET. | Retry every failed request. | A slow POST that is retried could create an account or an event twice. |
| Run the user service, its database and the frontend as Docker containers and the gateway as a systemd service on one AWS instance. | A separate managed database and host for each part. | One small server is enough for this project. Containers make the C# service and Postgres repeatable, and systemd restarts the gateway after a reboot. |
| Keep users and events in the user service's PostgreSQL database. | Put events in the main app's SQLite database. | The re-authentication check needs the password hash, which only the user service holds, so creating the event next to it avoids sharing credentials with another service. |
