const API_BASE = `http://${window.location.hostname}:8000/api`;
let accountHobbyRatings = {};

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
        const response = await fetch(`${API_BASE}/recommendations/${userId}/profile`, {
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

// ---- Account Profile --------------------------------------

async function loadAccountProfile() {
    const profileView = document.getElementById("profile-view");

    // Only run on the account page.
    if (!profileView) return;

    const userId = getUserId();

    if (!userId) {
        profileView.textContent = "Please log in to view your profile.";
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/profiles/${userId}`);

        if (!response.ok) {
            throw new Error("Failed to retrieve profile.");
        }

        const profile = await response.json();

        // Update displayed profile information.
        document.getElementById("view-name").textContent = profile.name || "";
        document.getElementById("view-email").textContent = profile.email || "";
        document.getElementById("view-zip").textContent = profile.home_zip_code || "";
        document.getElementById("view-bio").textContent = profile.bio || "";

        // Populate edit form.
        document.getElementById("edit-name").value = profile.name || "";
        document.getElementById("edit-email").value = profile.email || "";
        document.getElementById("edit-zip").value = profile.home_zip_code || "";
        document.getElementById("edit-bio").value = profile.bio || "";

        // Populate ZIP code inputs.
        document.getElementById("home-zip-input").value =
            profile.home_zip_code || "";

        document.getElementById("desired-zips-input").value =
            (profile.desired_zip_codes || []).join(", ");

        // Keep the two home ZIP inputs synchronized.
        accountHobbyRatings = profile.hobbies_rated || {};

        displayHobbyRatings();

    } catch (error) {
        console.error("Profile loading error:", error);
        profileView.textContent = "Unable to load your profile. Please try again.";
    }
}


function displayHobbyRatings() {
    const list = document.getElementById("hobby-ratings-list");

    if (!list) return;

    list.innerHTML = "";

    Object.entries(accountHobbyRatings).forEach(([hobby, rating]) => {
        const item = document.createElement("li");

        const hobbyText = document.createElement("span");
        hobbyText.textContent = `${hobby}: ${rating}/5 `;

        // Edit rating button
        const editButton = document.createElement("button");
        editButton.textContent = "Edit Rating";
        editButton.type = "button";
        editButton.onclick = () => changeHobbyRating(hobby);

        // Remove hobby button
        const removeButton = document.createElement("button");
        removeButton.textContent = "Remove";
        removeButton.type = "button";
        removeButton.onclick = () => removeHobbyRating(hobby);

        item.appendChild(hobbyText);
        item.appendChild(editButton);
        item.appendChild(removeButton);

        list.appendChild(item);
    });

    if (Object.keys(accountHobbyRatings).length === 0) {
        list.textContent = "No hobby ratings yet.";
    }
}

function changeHobbyRating(hobby) {
    const newRating = prompt(
        `Enter a new rating for ${hobby} (1-5):`,
        accountHobbyRatings[hobby]
    );

    // Cancel was pressed.
    if (newRating === null) return;

    const rating = Number(newRating);

    if (!Number.isInteger(rating) || rating < 1 || rating > 5) {
        alert("Please enter a whole number between 1 and 5.");
        return;
    }

    accountHobbyRatings[hobby] = rating;

    displayHobbyRatings();
}

function addHobbyRating() {
    const hobby = document.getElementById("hobby-name-input")
        .value.trim();

    const rating = parseInt(
        document.getElementById("hobby-rating-input").value
    );

    if (!hobby) {
        alert("Please enter a hobby.");
        return;
    }

    // Add or update the hobby rating
    accountHobbyRatings[hobby] = rating;

    displayHobbyRatings();

    document.getElementById("hobby-name-input").value = "";
}

function removeHobbyRating(hobby) {
    const confirmRemove = confirm(
        `Are you sure you want to remove ${hobby}?`
    );

    if (!confirmRemove) return;

    delete accountHobbyRatings[hobby];

    displayHobbyRatings();
}

// ---- Hobby-Based Recommendations ----------------------------
async function loadHobbyRecommendations() {
    const container = document.getElementById("hobby-recommendations-list");

    // Only run on pages containing the recommendation section.
    if (!container) return;

    const userId = getUserId();

    if (!userId) {
        container.textContent = "Please log in to see your recommendations.";
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE}/users/${userId}/recommendations/hobbies`
        );

        if (!response.ok) {
            throw new Error("Failed to load hobby recommendations.");
        }

        const data = await response.json();
        const recommendations = data.recommendations || [];

        container.innerHTML = "";

        // Remove duplicate events.
        const uniqueRecommendations = [
            ...new Map(
                recommendations.map(event => [
                    `${event.event_name}|${event.zip_code}|${event.event_location}`,
                    event
                ])
            ).values()
        ];

        if (uniqueRecommendations.length === 0) {
            container.textContent = "No hobby-based recommendations found.";
            return;
        }

        uniqueRecommendations.forEach(event => {
            const card = document.createElement("div");
            card.className = "recommendation-card";

            const name = document.createElement("h3");
            name.textContent = event.event_name;

            const location = document.createElement("p");
            location.textContent =
                `Location: ${event.event_location || "Not available"}`;

            const zip = document.createElement("p");
            zip.textContent =
                `ZIP Code: ${event.zip_code || "Not available"}`;

            const date = document.createElement("p");
            date.textContent = event.start_date_time
                ? `Date: ${new Date(event.start_date_time).toLocaleString()}`
                : "Date: Not available";

            card.appendChild(date);
            card.appendChild(name);
            card.appendChild(location);
            card.appendChild(zip);

            container.appendChild(card);
        });

    } catch (error) {
        console.error("Hobby recommendation error:", error);
        container.textContent =
            "Unable to load hobby recommendations. Please try again.";
    }
}

// ---- ZIP Code Recommendations ----------------------------
async function loadLocationRecommendations() {
    const container = document.getElementById("location-recommendations-list");

    // Only run on pages containing the recommendation section.
    if (!container) return;

    const userId = getUserId();

    if (!userId) {
        container.textContent = "Please log in to see your recommendations.";
        return;
    }

    try {
        const response = await fetch(
            `${API_BASE}/users/${userId}/recommendations/location`
        );

        if (!response.ok) {
            throw new Error("Failed to load recommendations.");
        }

        const data = await response.json();
        const recommendations = data.recommendations || [];

        container.innerHTML = "";

        // Temporarily remove duplicate event entries.
        const uniqueRecommendations = [
            ...new Map(
                recommendations.map(event => [
                    `${event.event_name}|${event.zip_code}|${event.event_location}`,
                    event
                ])
            ).values()
        ];

        if (uniqueRecommendations.length === 0) {
            container.textContent = "No location-based recommendations found.";
            return;
        }

        uniqueRecommendations.forEach(event => {
            const card = document.createElement("div");
            card.className = "recommendation-card";

            const name = document.createElement("h3");
            name.textContent = event.event_name;

            const location = document.createElement("p");
            location.textContent = `Location: ${event.event_location || "Not available"}`;

            const zip = document.createElement("p");
            zip.textContent = `ZIP Code: ${event.zip_code || "Not available"}`;

            const date = document.createElement("p");
            date.textContent = event.start_date_time
                ? `Date: ${new Date(event.start_date_time).toLocaleString()}`
                : "Date: Not available";

            card.appendChild(date);
            card.appendChild(name);
            card.appendChild(location);
            card.appendChild(zip);

            container.appendChild(card);
        });

    } catch (error) {
        console.error("Recommendation error:", error);
        container.textContent = "Unable to load recommendations. Please try again.";
    }
}

// Helper to display event ID lists
function displayEventList(elementId, events) {
    const list = document.getElementById(elementId);

    if (!list) return;

    list.innerHTML = "";

    if (!events || events.length === 0) {
        list.textContent = "None";
        return;
    }

    events.forEach(eventId => {
        const item = document.createElement("li");
        item.textContent = `Event ID: ${eventId}`;
        list.appendChild(item);
    });
}

// Display event ratings
function displayRatings(elementId, ratings) {
    const list = document.getElementById(elementId);

    if (!list) return;

    list.innerHTML = "";

    const entries = Object.entries(ratings || {});

    if (entries.length === 0) {
        list.textContent = "None";
        return;
    }

    entries.forEach(([name, rating]) => {
        const item = document.createElement("li");
        item.textContent = `${name}: ${rating}/5`;
        list.appendChild(item);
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
    document.addEventListener("DOMContentLoaded", function() {
        showLoginStatus();
        loadLocationRecommendations();
        loadHobbyRecommendations();
        loadAccountProfile();
    });
} else {
    showLoginStatus();
    loadLocationRecommendations();
    loadHobbyRecommendations();
    loadAccountProfile();
}
