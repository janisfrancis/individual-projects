// Starter: shows the time and a greeting. Features are added step by step.
// Use textContent (never innerHTML) for user input to avoid script injection.

function updateClock() {
  const now = new Date();
  document.getElementById("clock").textContent =
    now.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

  const hour = now.getHours();
  const part = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  document.getElementById("greeting").textContent = `Good ${part}`;
}

updateClock();
setInterval(updateClock, 1000);
