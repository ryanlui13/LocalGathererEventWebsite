# Security and Privacy

## Feature

**Re-authentication before posting an event.** To create an event, a signed-in
user must type their account password again. The password is checked on the
server against the stored hash. If it is wrong, the event is not created and the
user sees "Incorrect password. Please re-enter your password." LocalGather did
not have this before: until now anyone using a signed-in browser could post
events without proving who they were.

What the user sees: after filling in the Create an Event form and pressing
**Create Event**, a prompt asks them to re-enter their password. Cancelling the
prompt cancels the event. A correct password creates the event and returns the
user to the home page. A user who is not signed in is told to log in first.

## Implementation

The feature spans the browser, the gateway and the user service. The links below
point at the merged code on `main` (commit `4866ffb`).

- **Browser, asks for the password and sends it with the event:**
  [`app.js` lines 40-94](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/4866ffb758c72c692befbdee337497e3fd124c68/app.js#L40-L94).
  The submit handler checks that a user is signed in, calls `prompt()` for the
  password, and includes it in the JSON body to `POST /api/events/{userId}`.
- **Gateway, forwards the request:**
  [`programPath.py` lines 107-112](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/4866ffb758c72c692befbdee337497e3fd124c68/programPath.py#L107-L112).
  The gateway passes the request to the user service and relays its answer,
  including a 401 for a wrong password.
- **User service, the actual check:**
  [`Program.cs` lines 129-165](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/4866ffb758c72c692befbdee337497e3fd124c68/UserService_password/Program.cs#L129-L165).
  `POST /events/{userId}` looks up the user's credential, verifies the submitted
  password, and only then saves the event. It returns 404 for an unknown user,
  401 for a wrong or missing password, and 400 for a missing title.
- **Password verification:**
  [`password.cs` lines 30-31](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/4866ffb758c72c692befbdee337497e3fd124c68/UserService_password/password.cs#L30-L31).
  `MatchPassword` compares the typed password with the stored hash using BCrypt.
- **Storage:** the new `EventItem` table is added by the
  [`AddEvents` migration](https://github.com/CSCI-40500-77100-Fall-2026/se-project-group-2/blob/4866ffb758c72c692befbdee337497e3fd124c68/UserService_password/Migrations/20261104172957_AddEvents.cs).

The only library the feature relies on is **BCrypt.Net**, which the user service
already used to hash passwords. The password is never stored in the browser and
the service never returns it. The check order is deliberate: the password is
verified before the title is validated, so a caller without the password learns
nothing about the event data.

## Threat Addressed

**An unattended or hijacked signed-in session.** The browser remembers who is
signed in, so anyone who sits down at a signed-in computer, or who gets control
of the session, can act as that user. Without re-authentication that includes
creating events under the victim's name.

Asking for the password again before a sensitive action means a session alone is
not enough. The person must also know the secret that only the account owner
should have, which reduces the damage of a walked-away-from laptop, a shared
computer, or a session that someone else has taken over. The check happens on
the server, so it cannot be skipped by editing the page. A wrong password is
rejected with a 401 and nothing is saved.

## How to Try It

1. Open the app at <http://18.220.210.24:8080/login.html> and hard-refresh the
   page (Cmd+Shift+R) so you get the newest version.
2. Sign up with any email and a password of at least 8 characters. The top right
   of the page then shows "Logged in as" followed by your name.
3. Click **Create an Event** on the home page and fill in the form.
4. Press **Create Event**. A prompt asks for your password.
5. Enter a **wrong** password. Expected: an alert saying "Incorrect password.
   Please re-enter your password." and no event is created.
6. Press **Create Event** again and **Cancel** the prompt. Expected: "Event
   creation cancelled."
7. Press **Create Event** again and enter the **correct** password. Expected:
   "Event created successfully!" and you are returned to the home page.
8. Optional: click **Log Out**, then try to create an event. Expected: "Please
   log in before creating an event."

**Note for school Wi-Fi:** on the school network the page loads, but sign up,
log in and creating events fail with "Failed to connect to the backend server."
Try it from another network, such as a phone hotspot or home Wi-Fi. See the
last limitation below.

An automated version covers the same flow. From the repository root run
`./smoke-test.sh http://18.220.210.24:8000/api`. Two of its checks are
"event with wrong password is rejected" (expects 401) and "event with right
password is created" (expects 200).

## Limitations

- **The password prompt is the browser's `prompt()`.** It shows the typed
  password as plain text on screen. A proper masked password field in a small
  dialog would fix this.
- **No rate limiting.** An attacker at an unattended computer could keep guessing
  passwords through the prompt. Locking the account or slowing attempts after a
  few failures would be needed.
- **No encryption in transit.** The site is served over plain HTTP, so the
  password can be read by someone on the same network. HTTPS (TLS) on the server
  is needed to cover this.
- **The signed-in state lives in `localStorage`.** The user id is stored in the
  browser without a signed token or expiry, so it is not a real session. Anyone
  who can run script on the page can read it, and it does not time out. Server
  issued, expiring session tokens would be needed.
- **Only event creation is protected.** Changing a profile or other actions do
  not ask for the password again.
- **It does not help if the attacker already knows the password.**
- **It does not work correctly on school Wi-Fi.** The website is served on port
  8080 and the gateway on port 8000. When we tested on the school network, port
  8080 loaded but requests to port 8000 timed out, so login and event creation
  failed. The same requests worked from a phone hotspot, and the server itself
  was healthy. The school network appears to block outgoing connections to
  uncommon ports like 8000. To fix it, the gateway would need to be reachable
  through the same port as the site (for example by having the web server on
  port 8080 forward `/api` requests to the gateway), or the site would need to
  use standard ports 80 and 443.
