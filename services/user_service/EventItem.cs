using System.ComponentModel.DataAnnotations;

// An event created by a user (addEvents page).
public class EventItem
{
    [Key]
    public int Id { get; set; }
    public string Title { get; set; } = "";
    public string Date { get; set; } = "";
    public string Time { get; set; } = "";
    public string ZipCode { get; set; } = "";
    public string Address {get; set; } = "";
    public int Capacity { get; set; }
    public string Description { get; set; } = "";
    public int UserId { get; set; } // Links the event to the creator
}
