namespace CommunityService.Contracts;

// The JSON a client sends to POST /groups
public record SendMessageRequest(       
    string Text
);