using Microsoft.EntityFrameworkCore;
using System.Text.Json;
using Microsoft.EntityFrameworkCore.ChangeTracking;

public class PasswordDb(DbContextOptions<PasswordDb> options) : DbContext(options)
{
    public DbSet<UserCredential> Credentials => Set<UserCredential>();
    public DbSet<UserProfile> Profiles => Set<UserProfile>();

    public DbSet<EventItem> Events => Set<EventItem>(); // Add this line
    
    protected override void OnModelCreating(ModelBuilder model)
    {
        model.Entity<UserCredential>()
            .HasIndex(c => c.Email)
            .IsUnique();

        model.Entity<UserProfile>()
            .Property(p => p.EventsRated)
            .HasConversion(
                v => JsonSerializer.Serialize(v, (JsonSerializerOptions?)null),
                v => JsonSerializer.Deserialize<Dictionary<int, int>>(v, (JsonSerializerOptions?)null)
                    ?? new Dictionary<int, int>()
            )
            .Metadata.SetValueComparer(
                new ValueComparer<Dictionary<int, int>>(
                    (a, b) => JsonSerializer.Serialize(a, (JsonSerializerOptions?)null)
                        == JsonSerializer.Serialize(b, (JsonSerializerOptions?)null),
                    v => JsonSerializer.Serialize(v, (JsonSerializerOptions?)null).GetHashCode(),
                    v => v.ToDictionary(entry => entry.Key, entry => entry.Value)
                )
            );

        model.Entity<UserProfile>()
            .Property(p => p.EventsRated)
            .HasColumnType("jsonb");

        model.Entity<UserProfile>()
            .Property(p => p.HobbiesRated)
            .HasConversion(
                v => JsonSerializer.Serialize(v, (JsonSerializerOptions?)null),
                v => JsonSerializer.Deserialize<Dictionary<string, int>>(v, (JsonSerializerOptions?)null)
                    ?? new Dictionary<string, int>()
            )
            .Metadata.SetValueComparer(
                new ValueComparer<Dictionary<string, int>>(
                    (a, b) => JsonSerializer.Serialize(a, (JsonSerializerOptions?)null)
                        == JsonSerializer.Serialize(b, (JsonSerializerOptions?)null),
                    v => JsonSerializer.Serialize(v, (JsonSerializerOptions?)null).GetHashCode(),
                    v => v.ToDictionary(entry => entry.Key, entry => entry.Value)
                )
            );

        model.Entity<UserProfile>()
            .Property(p => p.HobbiesRated)
            .HasColumnType("jsonb");
    }
}