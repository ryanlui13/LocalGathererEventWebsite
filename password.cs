using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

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
    [Key, DatabaseGenerated(DatabaseGeneratedOption.None)]
    public int UserID {get; set;}
    public string DisplayName { get; set; } = "";
    public string? Introduction { get; set; } 
}