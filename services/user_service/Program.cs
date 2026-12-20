using Microsoft.EntityFrameworkCore;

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

    var newProfile = new UserProfile
    {
        UserID = newCred.UserID,
        Name = req.DisplayName,
        Email = email
    };

    db.Profiles.Add(newProfile);
    await db.SaveChangesAsync();

    return Results.Ok(new { user_id = newCred.UserID });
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
// GET /profiles/{userId}
app.MapGet("/profiles/{userId}", async (int userId, PasswordDb db) =>
{
    var profile = await db.Profiles
        .FirstOrDefaultAsync(t => t.UserID == userId);

    if (profile is null)
        return Results.NotFound("No such profile exists.");

    return Results.Ok(profile);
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
app.MapPut("/profiles/{userId}", async (int userId, ChangeProfile req, PasswordDb db) =>
{
    var profile = await db.Profiles
        .FirstOrDefaultAsync(p => p.UserID == userId);

    if (profile is null)
        return Results.NotFound("No such profile exists.");

    if (req.Name is not null)
        profile.Name = req.Name;

    if (req.Bio is not null)
        profile.Bio = req.Bio;

    if (req.HomeZipCode is not null)
        profile.HomeZipCode = req.HomeZipCode;

    if (req.DesiredZipCodes is not null)
        profile.DesiredZipCodes = req.DesiredZipCodes;

    if (req.EventsViewed is not null)
        profile.EventsViewed = req.EventsViewed;

    if (req.EventsSaved is not null)
        profile.EventsSaved = req.EventsSaved;

    if (req.EventsAttended is not null)
        profile.EventsAttended = req.EventsAttended;

    if (req.EventsDismissed is not null)
        profile.EventsDismissed = req.EventsDismissed;

    if (req.EventsRated is not null)
        profile.EventsRated = req.EventsRated;

    if (req.HobbiesRated is not null)
        profile.HobbiesRated = req.HobbiesRated;

    await db.SaveChangesAsync();

    return Results.Ok();
});

// POST /events/{userId}
// Creates an event after re-authenticating the user (security feature).
// The user must re-enter their password; it is checked against the stored
// BCrypt hash before anything is saved.
// Request:  EventCreateRequest (Title, Date, Time, ZipCode, Capacity, Description, Password)
// Returns:  200 OK with the new event id
//           400 Bad Request if the title is missing
//           401 Unauthorized if the password is incorrect
//           404 Not Found if the user does not exist
app.MapPost("/events/{userId}", async (int userId, EventCreateRequest request, PasswordDb db) =>
{
    var cred = await db.Credentials.FirstOrDefaultAsync(c => c.UserID == userId);
    if (cred is null)
        return Results.NotFound("User not found.");

    if (string.IsNullOrEmpty(request.Password) || !cred.MatchPassword(request.Password))
        return Results.Text("Incorrect password. Please re-enter your password.", statusCode: 401);

    if (string.IsNullOrWhiteSpace(request.Title))
        return Results.BadRequest("Event title is required.");

    var newEvent = new EventItem
    {
        Title = request.Title,
        Date = request.Date,
        Time = request.Time,
        ZipCode = request.ZipCode,
        CurrentCapacity = 0,
        MaxCapacity = request.Capacity,
        OpenRegistration = true,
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
record ChangeProfile(
    string? Name,
    string? Bio,
    string? HomeZipCode,
    List<string>? DesiredZipCodes,
    List<int>? EventsViewed,
    List<int>? EventsSaved,
    List<int>? EventsAttended,
    List<int>? EventsDismissed,
    Dictionary<int, int>? EventsRated,
    Dictionary<string, int>? HobbiesRated
);
record EventCreateRequest(string Title, string Date, string Time, string ZipCode, int Capacity, string Description, string Password);
