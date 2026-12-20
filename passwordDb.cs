using Microsoft.EntityFrameworkCore;

public class PasswordDb(DbContextOptions<PasswordDb> options) : DbContext(options)
{
    public DbSet<UserCredential> Credentials => Set<UserCredential>();
    public DbSet<UserProfile> Profiles => Set<UserProfile>();

    public DbSet<EventItem> Events => Set<EventItem>(); // Add this line
    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<UserCredential>().HasIndex(c => c.Email).IsUnique();
    }
}