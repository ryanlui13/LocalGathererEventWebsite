namespace CommunityService.Contracts;

// The JSON a client sends to POST /groups
public record CreateGroupRequest(
    string Name,           // required: the group's name
    string? Description,   // optional: can be left out or null
    int? EventId           // optional: set for an event's chat, null for a hobby group
);