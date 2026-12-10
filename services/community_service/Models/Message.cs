using System.ComponentModel.DataAnnotations;          
using System.ComponentModel.DataAnnotations.Schema;  

namespace CommunityService.Models;

public class Message
{
    [Key, DatabaseGenerated(DatabaseGeneratedOption.Identity)]
    public int MessageId { get; set; }

    public int GroupId { get; set; }

    // UserID of the sender, from the user-service
    public int SenderId { get; set; }

    public string Text { get; set; } = "";

    // Filled in by PostgreSQL (now())
    public DateTime SentAt { get; set; }
}