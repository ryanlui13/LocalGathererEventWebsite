namespace CommunityService.Models;

public class GroupMember
{
    // Together, GroupId + UserId form the primary key (see CommunityDb)
    public int GroupId { get; set; }

    public int UserId { get; set; }

    // Filled in by PostgreSQL (now())
    public DateTime JoinedAt { get; set; }
}