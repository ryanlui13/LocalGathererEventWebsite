using Microsoft.EntityFrameworkCore;

public class PasswordDb(DbContextOptions<PasswordDb> options) : DbContext(options)
{
    public DbSet<UserCredential> Credentials => Set<UserCredential>();
    public DbSet<UserProfile> Profiles => Set<UserProfile>();

    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<UserCredential>().HasIndex(c => c.Email).IsUnique();
    }
}