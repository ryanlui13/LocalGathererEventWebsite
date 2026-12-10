# test-community.ps1 - tests the community service endpoints
param(
    [string]$BaseUrl = "http://localhost:5067"   # <- change to your port
)

$script:passed = 0
$script:failed = 0

function Invoke-Api {
    param(
        [string]$Method,
        [string]$Path,
        [Nullable[int]]$UserId = $null,
        [object]$Body = $null
    )
    $headers = @{}
    if ($UserId -ne $null) { $headers["X-User-Id"] = "$UserId" }

    $params = @{
        Uri             = "$BaseUrl$Path"
        Method          = $Method
        Headers         = $headers
        UseBasicParsing = $true
    }
    if ($Body -ne $null) {
        $params["Body"]        = ($Body | ConvertTo-Json -Compress)
        $params["ContentType"] = "application/json"
    }

    try {
        $resp = Invoke-WebRequest @params
        return @{ Status = [int]$resp.StatusCode; Content = $resp.Content }
    }
    catch {
        if ($_.Exception.Response) {
            return @{ Status = [int]$_.Exception.Response.StatusCode; Content = "" }
        }
        Write-Host "  Could not reach $BaseUrl - is the service running?" -ForegroundColor Red
        exit 1
    }
}

function Test {
    param([string]$Name, [int]$Expected, [hashtable]$Result)
    if ($Result.Status -eq $Expected) {
        Write-Host ("PASS  {0,-45} {1}" -f $Name, $Result.Status) -ForegroundColor Green
        $script:passed++
    } else {
        Write-Host ("FAIL  {0,-45} expected {1}, got {2}" -f $Name, $Expected, $Result.Status) -ForegroundColor Red
        $script:failed++
    }
}

Write-Host "`nTesting $BaseUrl`n"

# ---------- Create group ----------
$r = Invoke-Api POST "/groups" 5 @{ name = "Chess Club"; description = "Weekly games" }
Test "Create group (user 5)" 201 $r
$groupId = ($r.Content | ConvertFrom-Json).groupId
Write-Host "      new groupId = $groupId"

Test "Create group without X-User-Id"   401 (Invoke-Api POST "/groups" $null @{ name = "No user" })
Test "Create group with empty name"     400 (Invoke-Api POST "/groups" 5 @{ name = "   " })
Test "Create group with 101-char name"  400 (Invoke-Api POST "/groups" 5 @{ name = ("a" * 101) })

# ---------- List groups ----------
Test "List groups"                      200 (Invoke-Api GET "/groups" 5)

# ---------- Join ----------
Test "User 7 joins"                     200 (Invoke-Api POST "/groups/$groupId/join" 7)
Test "User 7 joins again"               409 (Invoke-Api POST "/groups/$groupId/join" 7)
Test "Creator (5) joins own group"      409 (Invoke-Api POST "/groups/$groupId/join" 5)
Test "Join a group that doesn't exist"  404 (Invoke-Api POST "/groups/999999/join" 7)

# ---------- Send messages ----------
Test "User 7 sends a message"           201 (Invoke-Api POST "/groups/$groupId/messages" 7 @{ text = "Hello everyone!" })
Test "User 5 sends a message"           201 (Invoke-Api POST "/groups/$groupId/messages" 5 @{ text = "Welcome!" })
Test "Send an empty message"            400 (Invoke-Api POST "/groups/$groupId/messages" 7 @{ text = "" })
Test "Send a 1001-char message"         400 (Invoke-Api POST "/groups/$groupId/messages" 7 @{ text = ("a" * 1001) })
Test "Non-member (9) sends a message"   403 (Invoke-Api POST "/groups/$groupId/messages" 9 @{ text = "Let me in" })

# ---------- Load history ----------
$r = Invoke-Api GET "/groups/$groupId/messages" 5
Test "Load history (member)"            200 $r
$count = @($r.Content | ConvertFrom-Json).Count
Write-Host "      messages returned = $count (expected 2)"

$r = Invoke-Api GET "/groups/$groupId/messages?limit=1" 5
Test "Load history with limit=1"        200 $r
$count = @($r.Content | ConvertFrom-Json).Count
Write-Host "      messages returned = $count (expected 1)"

Test "Non-member (9) reads history"     403 (Invoke-Api GET "/groups/$groupId/messages" 9)
Test "Read history without X-User-Id"   401 (Invoke-Api GET "/groups/$groupId/messages")

# ---------- Leave ----------
Test "User 7 leaves"                    200 (Invoke-Api POST "/groups/$groupId/leave" 7)
Test "User 7 leaves again"              404 (Invoke-Api POST "/groups/$groupId/leave" 7)
Test "User 7 sends after leaving"       403 (Invoke-Api POST "/groups/$groupId/messages" 7 @{ text = "Still here?" })

# ---------- Summary ----------
Write-Host "`n$script:passed passed, $script:failed failed`n" -ForegroundColor Cyan