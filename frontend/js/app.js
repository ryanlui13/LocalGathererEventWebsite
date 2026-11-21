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

        const zipCode = document.getElementById("zip").value;
        const capacity = document.getElementById("capacity").value;
        const zipCodeError = window.EventInputValidation.validateEventZipCode(zipCode);
        const capacityError = window.EventInputValidation.validateEventCapacity(capacity);
        
        if (zipCodeError || capacityError) {
            alert(zipCodeError || capacityError);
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
            ZipCode: zipCode,
            Capacity: Number(capacity),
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

async function showLoginStatus() {
    const status = document.getElementById("login-status");
    const logouts = document.querySelectorAll(".logout-button");
    const userId = getUserId();

    // Hide any "Log In" links while logged in.
    document.querySelectorAll(".login-link").forEach(function(link) {
        link.style.display = userId ? "none" : "";
    });
    logouts.forEach(function(button) {
        button.style.display = userId ? "inline-block" : "none";
    });
    if (!status) {
        return;
    }

    status.classList.toggle("logged-in", Boolean(userId));
    if (!userId) {
        status.textContent = "You are not logged in.";
        return;
    }

    const cachedName = localStorage.getItem("displayName");
    status.textContent = "\u25CF Logged in as " + (cachedName || "user " + userId);

    // Look up the display name so the banner can greet the user by name.
    try {
        const response = await fetch(`${API_BASE}/profiles/${userId}`);
        if (response.ok) {
            const profile = await response.json();
            const name = profile.displayName || profile.DisplayName;
            if (name) {
                localStorage.setItem("displayName", name);
                status.textContent = "\u25CF Logged in as " + name;
            }
        }
    } catch (error) {
        console.error("Could not load profile name:", error);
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
            localStorage.removeItem("displayName");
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
            localStorage.removeItem("displayName");
            showLoginStatus();
            alert("Account created. You are now logged in.");
        }
    });
}

// Delegated so it works even if this script loads before the button exists.
document.addEventListener("click", function(event) {
    if (event.target && event.target.classList && event.target.classList.contains("logout-button")) {
        localStorage.removeItem("userId");
        localStorage.removeItem("displayName");
        showLoginStatus();
    }
});

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", showLoginStatus);
} else {
    showLoginStatus();
}
