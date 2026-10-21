# User Service Database
'''mermaid
erDiagram
    Credentials ||--|| Profiles : "has one"

    Credentials {
        int UserID PK "auto-generated (identity)"
        string Email UK "unique, lowercase"
        string PasswordHash "BCrypt hash"
    }

    Profiles {
        int UserID PK "copied from Credentials.UserID"
        string DisplayName
        string Introduction "nullable"
    }
'''
