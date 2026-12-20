using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Text.Json.Serialization;

public class UserCredential
{
    public string PasswordHash {get; private set;}

    [Key, DatabaseGenerated(DatabaseGeneratedOption.Identity)]
    public int UserID { get; set; }

    public string Email {get; private set;}

    private UserCredential() { }

    public UserCredential(string email, string password) 
    {
        Email = email;
        PasswordHash = BCrypt.Net.BCrypt.HashPassword(password);
    }
    
    public bool ChangePasswrod(string NewPassword, string OldPassword) 
    {
        if (!BCrypt.Net.BCrypt.Verify(OldPassword, PasswordHash)) return false;

        PasswordHash = BCrypt.Net.BCrypt.HashPassword(NewPassword);
        return true;

    } 

    public bool MatchPassword(string password)
    {return BCrypt.Net.BCrypt.Verify(password, PasswordHash);}

}


public class UserProfile
{
    [Key]
    [DatabaseGenerated(DatabaseGeneratedOption.None)]
    [JsonPropertyName("user_id")]
    public int UserID { get; set; }

    [JsonPropertyName("name")]
    public string Name { get; set; } = "";

    [JsonPropertyName("email")]
    public string Email { get; set; } = "";

    [JsonPropertyName("home_zip_code")]
    public string HomeZipCode { get; set; } = "";

    [JsonPropertyName("desired_zip_codes")]
    public List<string> DesiredZipCodes { get; set; } = new();

    [JsonPropertyName("bio")]
    public string? Bio { get; set; }

    [JsonPropertyName("events_viewed")]
    public List<int> EventsViewed { get; set; } = new();

    [JsonPropertyName("events_saved")]
    public List<int> EventsSaved { get; set; } = new();

    [JsonPropertyName("events_attended")]
    public List<int> EventsAttended { get; set; } = new();

    [JsonPropertyName("events_dismissed")]
    public List<int> EventsDismissed { get; set; } = new();

    [JsonPropertyName("events_rated")]
    public Dictionary<int, int> EventsRated { get; set; } = new();

    [JsonPropertyName("hobbies_rated")]
    public Dictionary<string, int> HobbiesRated { get; set; } = new();

    [NotMapped]
    [JsonPropertyName("friends")]
    public List<string> Friends { get; set; } = new();
}
