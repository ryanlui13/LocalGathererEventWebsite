using Microsoft.EntityFrameworkCore;
using CommunityService.Data;
using CommunityService.Models;
using CommunityService.Contracts;

var builder = WebApplication.CreateBuilder(args);

// Register CommunityDb so endpoints can receive it.
// The connection string comes from configuration — in Docker, from the
// environment variable ConnectionStrings__CommunityDb (never hard-code the password).
builder.Services.AddDbContext<CommunityDb>(options =>
    options.UseNpgsql(builder.Configuration.GetConnectionString("CommunityDb")));

var app = builder.Build();

// Create or update the tables on startup by applying any pending migrations.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<CommunityDb>();
    db.Database.Migrate();
}

// ---------- Helper: read the user ID the gateway put in the header ----------
static int? GetUserId(HttpContext ctx) =>
    int.TryParse(ctx.Request.Headers["X-User-Id"], out var id) ? id : null;


app.MapPost("/groups", async (CreateGroupRequest req, HttpContext ctx, CommunityDb db) =>
{
    if (GetUserId(ctx) is not int userId)
        return Results.Unauthorized();

    if (req.Name.Length > 100 || string.IsNullOrWhiteSpace(req.Name))
        return Results.BadRequest("Group name must be 1-100 characters.");
    if (req.Description?.Length > 500)
        return Results.BadRequest("Description too long");

    await using var tx = await db.Database.BeginTransactionAsync();

    var newGroup = new Group{Name = req.Name, Description = req.Description, EventId = req.EventId, CreatedBy = userId};
    db.Groups.Add(newGroup);
    await db.SaveChangesAsync();  


    db.GroupMembers.Add(new GroupMember { GroupId = newGroup.GroupId, UserId = userId});
    await db.SaveChangesAsync();

    await tx.CommitAsync();

    return Results.Created($"/groups/{newGroup.GroupId}", new { newGroup.GroupId });
});

app.MapPost("/groups/{id}/join", async (int id, HttpContext ctx, CommunityDb db) =>
{
    if (GetUserId(ctx) is not int userId)
        return Results.Unauthorized();

    if (!await db.Groups.AnyAsync(t => t.GroupId == id))
        return Results.NotFound("No such gorup exist");

    if (await db.GroupMembers.AnyAsync(m => m.GroupId == id && m.UserId == userId))
        return Results.Conflict("User already exist");
    
    db.GroupMembers.Add(new GroupMember{GroupId = id, UserId = userId});
    await db.SaveChangesAsync();

    return Results.Ok();

});


app.MapPost("/groups/{id}/leave", async(int id, HttpContext ctx, CommunityDb db) =>
{
    if (GetUserId(ctx) is not int userId)
        return Results.Unauthorized();

    if (!await db.Groups.AnyAsync(t => t.GroupId == id))
        return Results.NotFound("No such gorup exist");

    var deleted = await db.GroupMembers
        .Where(m => m.GroupId == id && m.UserId == userId)
        .ExecuteDeleteAsync();

    if (deleted == 0)
        return Results.NotFound("You are not a member of this group.");   

    await db.SaveChangesAsync();

    return Results.Ok();

});


app.MapPost("/groups/{id}/messages", async (int id, SendMessageRequest req, HttpContext ctx, CommunityDb db) =>
{
    if (GetUserId(ctx) is not int userId)
        return Results.Unauthorized();

    if (!await db.Groups.AnyAsync(t => t.GroupId == id))
        return Results.NotFound("No such gorup exist");
    

    if (!await db.GroupMembers.AnyAsync(m => m.GroupId == id && m.UserId == userId))
        return Results.StatusCode(403);

    if (string.IsNullOrWhiteSpace(req.Text) || req.Text.Length > 1000)
        return Results.BadRequest("text too long");


    var NewText = new Message{GroupId = id, SenderId = userId, Text = req.Text};

    db.Messages.Add(NewText); 
    await db.SaveChangesAsync();


    return Results.Created($"/groups/{id}/messages/{NewText.MessageId}", new { NewText.MessageId, NewText.SentAt });
});

app.MapGet("/groups", async (int? eventId, HttpContext ctx, CommunityDb db) => 
{

    if (GetUserId(ctx) is null)
        return Results.Unauthorized();

    var query = db.Groups.AsQueryable();

    var groups = await query
        .OrderBy(g => g.Name)
        .Select(g => new { g.GroupId, g.Name, g.Description, g.EventId })
        .ToListAsync();

    return Results.Ok(groups);
});


app.MapGet("/groups/{id}/messages", async(int id, DateTime? before, int? limit, HttpContext ctx, CommunityDb db) =>
{
    if (GetUserId(ctx) is not int userId)
        return Results.Unauthorized();

    if (!await db.Groups.AnyAsync(t => t.GroupId == id))
        return Results.NotFound("No such gorup exist");

    if (!await db.GroupMembers.AnyAsync(m => m.GroupId == id && m.UserId == userId))
        return Results.StatusCode(403);

    var pageSize = Math.Clamp(limit ?? 50, 1, 100); 

    var query = db.Messages.Where(m => m.GroupId == id);
    if (before is not null)
        query = query.Where(m => m.SentAt < before);

    var messages = await query
        .OrderByDescending(m => m.SentAt)
        .Take(pageSize)
        .Select(m => new { m.MessageId, m.SenderId, m.Text, m.SentAt })
        .ToListAsync();

    return Results.Ok(messages);
});



app.Run();