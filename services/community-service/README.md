# Community Service

Manages groups (event chats and hobby groups), group membership, and messages for LocalGather.

- **Stack:** C# / ASP.NET Core (.NET 10), Entity Framework Core, PostgreSQL
- **Owns its own database.** No other service reads it directly.
- **Private service:** only the gateway calls it.

## Authentication

This service does not handle login. The gateway authenticates the user and passes
their ID in the `X-User-Id` header. Requests without it return `401`.

> **Known limitation:** this is safe only while the service is unreachable from outside
> the private network. It should be replaced with sessions or tokens later.

## API

| Method | Path | Description | Responses |
|---|---|---|---|
| POST | `/groups` | Create a group; the creator joins automatically | 201, 400, 401 |
| GET | `/groups?eventId={id}` | List groups (optionally for one event) | 200, 401 |
| POST | `/groups/{id}/join` | Join a group | 200, 401, 404, 409 |
| POST | `/groups/{id}/leave` | Leave a group | 200, 401, 404 |
| POST | `/groups/{id}/messages` | Send a message (members only) | 201, 400, 401, 403, 404 |
| GET | `/groups/{id}/messages?before={time}&limit={n}` | Load history, newest first (members only; limit 1–100, default 50) | 200, 401, 403, 404 |

### Request bodies

```json
// POST /groups
{ "name": "Chess Club", "description": "Weekly games", "eventId": null }

// POST /groups/{id}/messages
{ "text": "Hello everyone!" }
```

## Data model

- **Groups:** GroupId, Name (≤100), Description (≤500), EventId (nullable), CreatedBy, CreatedAt
- **GroupMembers:** (GroupId, UserId) composite key, which prevents joining twice, even under concurrent requests
- **Messages:** MessageId, GroupId, SenderId, Text (≤1000), SentAt; indexed by (GroupId, SentAt) for paging

User IDs come from the user-service and are stored without a foreign key (separate databases).

## Running locally

```bash
docker run --name community-db-dev -e POSTGRES_PASSWORD=devpass -e POSTGRES_DB=community -p 5433:5432 -d postgres:16
export ConnectionStrings__CommunityDb="Host=localhost;Port=5433;Database=community;Username=postgres;Password=devpass"
dotnet run
```

Migrations are applied automatically at startup.

## Testing

```powershell
.\test-community.ps1 -BaseUrl http://localhost:<port>
```

Covers all endpoints, including 400, 401, 403, 404, and 409 cases.

## Next steps

- Docker image and `docker-compose.yml` entries
- Gateway routes
- Real-time messages (SignalR)