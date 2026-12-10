using System.ComponentModel.DataAnnotations;    
using System.ComponentModel.DataAnnotations.Schema;   

namespace CommunityService.Models;

public class Group
{
    [Key, DatabaseGenerated(DatabaseGeneratedOption.Identity)]
    public int GroupId { get; set; }

    public string Name { get; set; } = "";

    public string? Description { get; set; }

    // Set for an event's chat group; null for a hobby group
    public int? EventId { get; set; }

    // UserID from the user-service (no foreign key: different database)
    public int CreatedBy { get; set; }

    // Filled in by PostgreSQL (now()) — leave unset when creating
    public DateTime CreatedAt { get; set; }
}