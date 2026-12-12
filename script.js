
const membersContainer = document.getElementById("members-container");
const availableCount = document.getElementById("available-count");
const totalCount = document.getElementById("total-count");
const teamStatus = document.getElementById("team-status");
const errorMessage = document.getElementById("error-message");

let members = [];

async function loadMembers() {
    try {
        teamStatus.textContent = "Loading members...";

        const response = await fetch("/members");

        if (!response.ok) {
            throw new Error("Unable to load team members.");
        }

        members = await response.json();

        renderMembers();

        teamStatus.textContent = "Team loaded successfully";

    } catch (error) {
        teamStatus.textContent = "Loading failed";
        errorMessage.textContent = error.message;
    }
}

function updateCount() {
    const count = members.filter(member => member.available).length;

    availableCount.textContent = count;
    totalCount.textContent = `Out of ${members.length} team members`;
}

function renderMembers() {
    membersContainer.innerHTML = "";

    members.forEach(member => {

        const card = document.createElement("div");

        card.className = `member-card ${
            member.available ? "" : "unavailable"
        }`;

        const info = document.createElement("div");
        info.className = "member-info";

        const name = document.createElement("h3");
        name.textContent = member.name;

        const role = document.createElement("p");
        role.textContent = member.role;

        const status = document.createElement("span");
        status.className = "status";
        status.textContent = member.available ? "Available" : "Unavailable";

        info.append(name, role, status);

        const toggle = document.createElement("input");
        toggle.type = "checkbox";
        toggle.className = "toggle";
        toggle.checked = member.available;
        toggle.setAttribute("aria-label", `Availability for ${member.name}`);

        toggle.addEventListener("change", () => {
            changeAvailability(member.id, toggle);
        });

        card.append(info, toggle);

        membersContainer.appendChild(card);
    });

    updateCount();
}

async function changeAvailability(memberId, toggle) {

    const member = members.find(m => m.id === memberId);

    if (!member) return;

    const previousState = member.available;
    const newState = toggle.checked;

    // Keep the old state visible until server confirmation.
    toggle.checked = previousState;
    toggle.disabled = true;

    errorMessage.textContent = "";

    try {
        const response = await fetch(`/members/${memberId}`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                available: newState
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Update failed.");
        }

        // Update UI only after successful server confirmation.
        member.available = result.available;

        renderMembers();

    } catch (error) {

        // Restore the previous state.
        toggle.checked = previousState;
        errorMessage.textContent = error.message ||
            "Something went wrong. Please try again.";

    } finally {
        toggle.disabled = false;
    }
}

loadMembers();
