using Microsoft.EntityFrameworkCore;
using CommunityService.Models;

namespace CommunityService.Data;

public class CommunityDb : DbContext
{
    public CommunityDb(DbContextOptions<CommunityDb> options) : base(options) { }

    public DbSet<Group> Groups => Set<Group>();
    public DbSet<GroupMember> GroupMembers => Set<GroupMember>();
    public DbSet<Message> Messages => Set<Message>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        // ---------- Groups ----------
        modelBuilder.Entity<Group>(group =>
        {
            group.HasKey(g => g.GroupId);

            group.Property(g => g.Name)
                 .IsRequired()
                 .HasMaxLength(100);

            group.Property(g => g.Description)
                 .HasMaxLength(500);

            group.Property(g => g.CreatedAt)
                 .HasDefaultValueSql("now()");

            // Find an event's chat group quickly
            group.HasIndex(g => g.EventId);
        });

        // ---------- GroupMembers ----------
        modelBuilder.Entity<GroupMember>(member =>
        {
            // Composite key: a user can join a group only once
            member.HasKey(m => new { m.GroupId, m.UserId });

            member.Property(m => m.JoinedAt)
                  .HasDefaultValueSql("now()");

            // Deleting a group removes its memberships
            member.HasOne<Group>()
                  .WithMany()
                  .HasForeignKey(m => m.GroupId)
                  .OnDelete(DeleteBehavior.Cascade);

            // Find all groups a user belongs to quickly
            member.HasIndex(m => m.UserId);
        });

        // ---------- Messages ----------
        modelBuilder.Entity<Message>(message =>
        {
            message.HasKey(m => m.MessageId);

            message.Property(m => m.Text)
                   .IsRequired()
                   .HasMaxLength(1000);

            message.Property(m => m.SentAt)
                   .HasDefaultValueSql("now()");

            // Deleting a group removes its messages
            message.HasOne<Group>()
                   .WithMany()
                   .HasForeignKey(m => m.GroupId)
                   .OnDelete(DeleteBehavior.Cascade);

            // Load a group's history in time order quickly
            message.HasIndex(m => new { m.GroupId, m.SentAt });
        });
    }
}