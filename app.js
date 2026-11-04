const API_BASE = `http://${window.location.hostname}:8000/api`;

// The logged-in user's id, saved in the browser after login.
function getUserId() {
    return localStorage.getItem("userId");
}

//update profile
async function handleProfileUpdate(event, userId) {
    event.preventDefault();

    const payload = {
        DisplayName: document.getElementById("edit-name").value,
        Introduction: document.getElementById("edit-bio").value
    };

    try {
        const response = await fetch(`${API_BASE}/profiles/${userId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            const errorText = await response.text();
            alert("Failed to update profile: " + errorText);
            return;
        }

        alert("Profile updated successfully!");
        location.reload(); // Refresh to show changes
    } catch (error) {
        console.error("Network error:", error);
    }

}

//re-authenticate when someone posts/creates an event. 
const eventForm = document.getElementById("event-form");

if (eventForm) {
    eventForm.addEventListener("submit", async function(event) {
        event.preventDefault(); // Stop the page from reloading

        const userId = getUserId();
        if (!userId) {
            alert("Please log in before creating an event.");
            return;
        }

        // Quick re-authentication prompt for the sensitive action
        const password = prompt("Please re-enter your password to confirm creating this event:");
        if (!password) {
            alert("Event creation cancelled. Password required.");
            return;
        }

        // Gather the form data
        const payload = {
            Title: document.getElementById("title").value,
            Date: document.getElementById("date").value,
            Time: document.getElementById("time").value,
            ZipCode: document.getElementById("zip").value,
            Capacity: parseInt(document.getElementById("capacity").value) || 0,
            Description: document.getElementById("description").value,
            Password: password // Passed along for C# to verify
        };

        try {
            const response = await fetch(`${API_BASE}/events/${userId}`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                const errorText = await response.text();
                alert("Error: " + errorText);
                return;
            }

            alert("Event created successfully!");
            window.location.href = "index.html"; // Send them back home

        } catch (error) {
            console.error("Network error:", error);
            alert("Failed to connect to the backend server.");
        }
    });
}

// ---- Sign up / log in -------------------------------------------------

async function postJson(path, payload) {
    const response = await fetch(`${API_BASE}${path}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
    });
    const text = await response.text();
    return { ok: response.ok, text };
}

function showLoginStatus() {
    const status = document.getElementById("login-status");
    const logout = document.getElementById("logout-button");
    if (!status) {
        return;
    }
    const userId = getUserId();
    status.textContent = userId
        ? `You are logged in (user id ${userId}).`
        : "You are not logged in.";
    if (logout) {
        logout.style.display = userId ? "inline-block" : "none";
    }
}

async function handleAuth(path, payload) {
    try {
        const result = await postJson(path, payload);
        if (!result.ok) {
            alert("Failed: " + result.text);
            return null;
        }
        return JSON.parse(result.text);
    } catch (error) {
        console.error("Network error:", error);
        alert("Failed to connect to the backend server.");
        return null;
    }
}

const loginForm = document.getElementById("login-form");
if (loginForm) {
    loginForm.addEventListener("submit", async function(event) {
        event.preventDefault();
        const data = await handleAuth("/login", {
            Email: document.getElementById("login-email").value,
            Password: document.getElementById("login-password").value
        });
        if (data) {
            localStorage.setItem("userId", data.userID);
            showLoginStatus();
        }
    });
}

const signupForm = document.getElementById("signup-form");
if (signupForm) {
    signupForm.addEventListener("submit", async function(event) {
        event.preventDefault();
        const data = await handleAuth("/signup", {
            DisplayName: document.getElementById("signup-name").value,
            Email: document.getElementById("signup-email").value,
            Password: document.getElementById("signup-password").value
        });
        if (data) {
            localStorage.setItem("userId", data.userID);
            showLoginStatus();
            alert("Account created. You are now logged in.");
        }
    });
}

const logoutButton = document.getElementById("logout-button");
if (logoutButton) {
    logoutButton.addEventListener("click", function() {
        localStorage.removeItem("userId");
        showLoginStatus();
    });
}

showLoginStatus();
