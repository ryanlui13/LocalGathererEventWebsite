using Microsoft.EntityFrameworkCore;

//event data for addevent page 
public class EventItem
{
    [Key]
    public int Id { get; set; }
    public string Title { get; set; } = "";
    public string Date { get; set; } = "";
    public string Time { get; set; } = "";
    public string ZipCode { get; set; } = "";
    public int Capacity { get; set; }
    public string Description { get; set; } = "";
    public int UserId { get; set; } // Links the event to the creator
}

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<PasswordDb>(opt =>
    opt.UseNpgsql(builder.Configuration.GetConnectionString("Db")));

var app = builder.Build();

// Applies database migrations on startup so the tables exist in a new container.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<PasswordDb>();
    db.Database.Migrate();
}

app.MapGet("/", () => "UserService is running");


// POST /signup
// Registers a new user by creating a credential and a matching profile.
// Request:  SignupRequest (Email, Password, DisplayName)
// Returns:  200 OK with the new UserID
//           400 Bad Request if the email or password is invalid
//           409 Conflict if the email is already registered
app.MapPost("/signup", async (SignupRequest req, PasswordDb db) => 
{
    var email = req.Email.Trim().ToLowerInvariant();

    if (!email.Contains('@'))
        return Results.BadRequest("Invalid email.");
    if (req.Password.Length < 8)
        return Results.BadRequest("Bad password.");
    if (await db.Credentials.AnyAsync(t => t.Email == email))
        return Results.Conflict("Email already registered.");

    var newCred = new UserCredential(email, req.Password);
    db.Credentials.Add(newCred);
    await db.SaveChangesAsync();

    db.Profiles.Add(new UserProfile { UserID = newCred.UserID, DisplayName = req.DisplayName });
    await db.SaveChangesAsync();

    return Results.Ok(new{newCred.UserID});
});


// POST /login
// Verifies a user's email and password.
// Request:  LoginRequest (Email, Password)
// Returns:  200 OK with the UserID
//           401 Unauthorized if the email or password is incorrect
app.MapPost("/login", async (LoginRequest req, PasswordDb db) =>
{
    var cred = await db.Credentials.FirstOrDefaultAsync(t => t.Email == req.Email);

    if (cred is null || !cred.MatchPassword(req.Password))  
        return Results.Unauthorized();

    return Results.Ok(new{cred.UserID});

});

// GET /profiles/{userId}
// Retrieves the public profile of the specified user.
// Returns:  200 OK with the profile
//           404 Not Found if no profile exists
app.MapGet("/profiles/{userId}", async(int UserID, PasswordDb db) => 
{
    var cred = await db.Profiles.FirstOrDefaultAsync(t => t.UserID == UserID);
    if (cred is null) return Results.NotFound("No such profile exists");

    return Results.Ok(cred);

}); 


// POST /change-password
// Changes a user's password after verifying the current password.
// Note: Authentication tokens are not implemented; the request is assumed
//       to originate from the account owner.
// Request:  ChangePasswordRequest (Email, OldPassword, NewPassword)
// Returns:  200 OK on success
//           400 Bad Request if the new password is too short or the old password is incorrect
//           404 Not Found if no account exists with the given email
//assuem the request in make inside the owner account
app.MapPost("/change-password", async(ChangePasswordRequest req, PasswordDb db)=> 
{
    if (req.NewPassword.Length < 8)
        return Results.BadRequest("Bad password.");

    var cred = await db.Credentials.FirstOrDefaultAsync(c => c.Email == req.Email);

    if (cred is null) return Results.NotFound("No account with that email.");

    if (!cred.ChangePasswrod(req.NewPassword, req.OldPassword))
        return Results.BadRequest("Old Password is wrong");

    await db.SaveChangesAsync();
    return Results.Ok();
    
});


// PUT /profiles/{userId}
// Updates the display name and/or introduction of the specified user.
// Fields omitted from the request remain unchanged.
// Request:  ChangeProfile (DisplayName?, Introduction?)
// Returns:  200 OK on success
//           404 Not Found if no profile exists
app.MapPut("/profiles/{userId}", async(int UserID, ChangeProfile req, PasswordDb db) =>
{
    var cred = await db.Profiles.FirstOrDefaultAsync(c => c.UserID == UserID);

    if (cred is null) return Results.NotFound("No account with that email.");

    if (req.DisplayName is not null)
        cred.DisplayName = req.DisplayName;

    if (req.Introduction is not null)
        cred.Introduction = req.Introduction;

    await db.SaveChangesAsync();

    return Results.Ok();

});

//create event (addevents page security feature)
//POST /events/{user_id}
//take in user id as input
//check if user's entered password matches w/ the hashed password in db 
//return success or error based on whether it worked.
//if successful, let the user post event.
//if not successful, tell user to retenter the password.
app.MapPost("/events/{userID}", async (int UserID, EventCreateRequest request, AppDbContext db) =>
{
    //find user
    var user = await db.Users.FindAsync(userId);
    if (user == null)
    {
        return Results.NotFound("User not found.");
    }

    //check if entered password 
    if (!cred.MatchPassword(request.Password))
    {
        return Results.BadRequest("Incorrect password. Please re-enter your password.");
    }

    //database 
    var newEvent = new EventItem
    {
        Title = request.Title,
        Date = request.Date,
        Time = request.Time,
        ZipCode = request.ZipCode,
        Capacity = request.Capacity,
        Description = request.Description,
        UserId = userId
    };

    db.Events.Add(newEvent);
    await db.SaveChangesAsync();

    return Results.Ok(new { message = "Event created successfully!", eventId = newEvent.Id });
});

app.Run();

record SignupRequest(string Email, string Password, string DisplayName);
record LoginRequest(string Email, string Password);
record ChangePasswordRequest(string Email, string OldPassword, string NewPassword);
record ChangeProfile(string? DisplayName, string? Introduction);

record EventCreateRequest(string Title, string Date, string Time, string ZipCode, int Capacity, string Description, string Password);
