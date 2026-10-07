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
        hashing[Password Hashing]
        dbCommunication[Database Communication: JS - DB - Heap Rank]
    end
    subgraph Integrated Services
        Integrated[To be defined]
    end
    subgraph Shared Infrastructure
    seed[(Seed Database File - Dataset)]
    end
    browser --> account
    browser --> addEvent
    browser --> index
    account --> hashing
    account --> dbCommunication
    addEvent --> dbCommunication
    index --> recommend
    dbCommunication --> seed
    dbPath --> dbCommunication
    nycAPI --> dbCommunication
    mapsAPI --> dbCommunication
    sendGrid --> account
```

## Qualities

<The non-functional qualities you decided matter most, per Table 4.2 and
Figure 4.4, and what you traded away to get them.>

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
