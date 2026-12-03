// ============================================
// IMPORTANT: Replace this with your real API URL
// after running `sam deploy`
// ============================================
const API_URL = "https://27fardhinf.execute-api.us-east-1.amazonaws.com/Prod/count";   // e.g. https://xxxxxx.execute-api.region.amazonaws.com/Prod/count

async function updateVisitorCount() {
    const counterElement = document.getElementById("visitor-count");

    if (API_URL === "YOUR_API_GATEWAY_URL_HERE") {
        counterElement.textContent = "—";
        console.warn("API_URL is not configured yet. Update script.js after deployment.");
        return;
    }

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            }
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        counterElement.textContent = data.count.toLocaleString();
    } catch (error) {
        console.error("Failed to fetch visitor count:", error);
        counterElement.textContent = "—";
    }
}

// Run when the page loads
document.addEventListener("DOMContentLoaded", updateVisitorCount);
