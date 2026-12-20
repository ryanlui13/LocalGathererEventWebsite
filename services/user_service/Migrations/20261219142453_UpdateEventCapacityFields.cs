using System.Collections.Generic;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace UserService.Migrations
{
    /// <inheritdoc />
    public partial class UpdateEventCapacityFields : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.RenameColumn(
                name: "Introduction",
                table: "Profiles",
                newName: "Bio");

            migrationBuilder.RenameColumn(
                name: "DisplayName",
                table: "Profiles",
                newName: "Name");

            migrationBuilder.RenameColumn(
                name: "Capacity",
                table: "Events",
                newName: "MaxCapacity");

            migrationBuilder.AddColumn<List<string>>(
                name: "DesiredZipCodes",
                table: "Profiles",
                type: "text[]",
                nullable: false,
                defaultValueSql: "'{}'::text[]");

            migrationBuilder.AddColumn<string>(
                name: "Email",
                table: "Profiles",
                type: "text",
                nullable: false,
                defaultValue: "");

            migrationBuilder.AddColumn<List<int>>(
                name: "EventsAttended",
                table: "Profiles",
                type: "integer[]",
                nullable: false,
                defaultValueSql: "'{}'::integer[]");

            migrationBuilder.AddColumn<List<int>>(
                name: "EventsDismissed",
                table: "Profiles",
                type: "integer[]",
                nullable: false,
                defaultValueSql: "'{}'::integer[]");

            migrationBuilder.AddColumn<string>(
                name: "EventsRated",
                table: "Profiles",
                type: "jsonb",
                nullable: false,
                defaultValue: "{}");

            migrationBuilder.AddColumn<List<int>>(
                name: "EventsSaved",
                table: "Profiles",
                type: "integer[]",
                nullable: false,
                defaultValueSql: "'{}'::integer[]");

            migrationBuilder.AddColumn<List<int>>(
                name: "EventsViewed",
                table: "Profiles",
                type: "integer[]",
                nullable: false,
                defaultValueSql: "'{}'::integer[]");

            migrationBuilder.AddColumn<string>(
                name: "HobbiesRated",
                table: "Profiles",
                type: "jsonb",
                nullable: false,
                defaultValue: "{}");

            migrationBuilder.AddColumn<string>(
                name: "HomeZipCode",
                table: "Profiles",
                type: "text",
                nullable: false,
                defaultValue: "");

            migrationBuilder.AddColumn<int>(
                name: "CurrentCapacity",
                table: "Events",
                type: "integer",
                nullable: false,
                defaultValue: 0);

            migrationBuilder.AddColumn<bool>(
                name: "OpenRegistration",
                table: "Events",
                type: "boolean",
                nullable: false,
                defaultValue: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropColumn(
                name: "DesiredZipCodes",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "Email",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "EventsAttended",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "EventsDismissed",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "EventsRated",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "EventsSaved",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "EventsViewed",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "HobbiesRated",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "HomeZipCode",
                table: "Profiles");

            migrationBuilder.DropColumn(
                name: "CurrentCapacity",
                table: "Events");

            migrationBuilder.DropColumn(
                name: "OpenRegistration",
                table: "Events");

            migrationBuilder.RenameColumn(
                name: "Name",
                table: "Profiles",
                newName: "DisplayName");

            migrationBuilder.RenameColumn(
                name: "Bio",
                table: "Profiles",
                newName: "Introduction");

            migrationBuilder.RenameColumn(
                name: "MaxCapacity",
                table: "Events",
                newName: "Capacity");
        }
    }
}
