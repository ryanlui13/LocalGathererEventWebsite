# Tests for UserService. Change the port to match "Now listening on:" in your dotnet run terminal.
$base = "http://localhost:5109"

# Helper: sends a request and prints the status code and response, even for errors (4xx/5xx).
function Call($method, $path, $body) {
    $params = @{ Method = $method; Uri = "$base$path"; UseBasicParsing = $true }
    if ($body) {
        $params.Body = ($body | ConvertTo-Json)
        $params.ContentType = "application/json"
    }
    try {
        $r = Invoke-WebRequest @params
        Write-Host "$method $path -> $($r.StatusCode)" -ForegroundColor Green
        Write-Host $r.Content
    }
    catch {
        $resp = $_.Exception.Response
        if ($resp) {
            $text = ""
            try {
                $reader = New-Object System.IO.StreamReader($resp.GetResponseStream())
                $text = $reader.ReadToEnd()
            } catch {}
            if (-not $text -and $_.ErrorDetails) { $text = $_.ErrorDetails.Message }
            Write-Host "$method $path -> $([int]$resp.StatusCode)" -ForegroundColor Yellow
            Write-Host $text
        }
        else {
            Write-Host "$method $path -> could not connect: $($_.Exception.Message)" -ForegroundColor Red
        }
    }
    Write-Host ""
}

Write-Host "===== SERVICE =====" -ForegroundColor Cyan
Call GET "/"

Write-Host "===== SIGN UP =====" -ForegroundColor Cyan
# expect 200 + userID
Call POST "/signup" @{ email = "adrian@test.com"; password = "password123"; displayName = "Adrian" }
# expect 409 (duplicate)
Call POST "/signup" @{ email = "adrian@test.com"; password = "password123"; displayName = "Adrian" }
# expect 400 (password too short)
Call POST "/signup" @{ email = "short@test.com"; password = "abc"; displayName = "Short" }
# expect 400 (invalid email)
Call POST "/signup" @{ email = "not-an-email"; password = "password123"; displayName = "NoEmail" }

Write-Host "===== LOGIN =====" -ForegroundColor Cyan
# expect 200
Call POST "/login" @{ email = "adrian@test.com"; password = "password123" }
# expect 401 (wrong password)
Call POST "/login" @{ email = "adrian@test.com"; password = "wrongpassword" }
# expect 401 (unknown email)
Call POST "/login" @{ email = "nobody@test.com"; password = "password123" }

Write-Host "===== VIEW PROFILE =====" -ForegroundColor Cyan
# expect 200 (change 1 to the userID from sign up if different)
Call GET "/profiles/1"
# expect 404
Call GET "/profiles/9999"

Write-Host "===== CHANGE PASSWORD =====" -ForegroundColor Cyan
# expect 200
Call POST "/change-password" @{ email = "adrian@test.com"; oldPassword = "password123"; newPassword = "newpassword456" }
# expect 400 or 401 (wrong old password)
Call POST "/change-password" @{ email = "adrian@test.com"; oldPassword = "wrongpassword"; newPassword = "anotherpass789" }
# expect 400 (new password too short)
Call POST "/change-password" @{ email = "adrian@test.com"; oldPassword = "newpassword456"; newPassword = "abc" }
# expect 200 (new password works)
Call POST "/login" @{ email = "adrian@test.com"; password = "newpassword456" }
# expect 401 (old password no longer works)
Call POST "/login" @{ email = "adrian@test.com"; password = "password123" }

Write-Host "===== EDIT PROFILE =====" -ForegroundColor Cyan
# expect 200
Call PUT "/profiles/1" @{ displayName = "Adrian H"; introduction = "Hello!" }
# expect 200, display name should stay "Adrian H"
Call PUT "/profiles/1" @{ introduction = "Updated intro" }
# expect 200 with displayName "Adrian H" and introduction "Updated intro"
Call GET "/profiles/1"
# expect 404
Call PUT "/profiles/9999" @{ displayName = "Ghost" }