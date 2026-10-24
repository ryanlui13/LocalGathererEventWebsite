# Architecture

Models here are **diagrams-as-code**, kept in this repository and reviewed like
code, rather than as standalone UML documents. Mermaid renders directly on
GitHub, so a diagram in this file stays readable without any tooling. Flowchart
syntax, including `subgraph` for layers, is documented at
<https://mermaid.js.org/syntax/flowchart.html>.

## Layers

<How your system decomposes into layers, and what each layer is responsible
for. See Engineering Software Products Figures 4.10 and 4.11. Use one
`subgraph` per layer, named for the concern it owns. Replace the example
below.>

```mermaid
graph TD
    subgraph Browser UI
        browser[Web Browser]
    end
    subgraph UI Management
        account[Account Page]
        addEvent[Add Events Page]
        index[Index - Main Page]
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
    subgraph Integrated Services
        userService[User Service - ASP.NET Core: sign-up, login, profiles, password hashing]
        userDB[(User Service PostgreSQL - Credentials, Profiles)]
    end
    subgraph Shared Infrastructure
    seed[(Seed Database File - Dataset)]
    end
    browser --> account
    browser --> addEvent
    browser --> index
    account -->|HTTP + JSON| userService
    userService --> userDB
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

<Record the decisions worth remembering, and what you rejected. A design you
considered and dropped is often more informative than the one you kept, and
these notes are what a design defense draws on. Technology choices, per
Table 4.8, belong here too.>

| Decision | Alternatives considered | Why this one |
| --- | --- | --- |
| <decision> | <what else> | <reasoning> |
| Use Single-Factor JWT authentication w/ password hashing and standard username/password login.|  Mandatory MFA with a limited session time. | Avoid forcing users to go through multi-factor verification when signing in. Users can sign up quickly. It's efficient to use so more people will still use our website. |
| Clean and store all data being used for our project locally in SQL database tables. | Fetch live data from live API's every time a user makes a request.  | Minimize API latency and have reliable system avaliability. |
| Keep entire database under 10 MB | Run a standalone database server in cloud | minimize storage overhead and eliminate cloud database hosting expenses. |
|Use heaps to provide personalized user recommendations. | Use deep learning models like pytorch to provide recommendations. | Reduce complexity and memory overhead. |
