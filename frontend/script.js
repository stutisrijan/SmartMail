const rangeSelect = document.getElementById("range");
const customDates = document.getElementById("customDates");
const loader = document.getElementById("loader");
const container = document.getElementById("emails");

// Show / hide custom date inputs
rangeSelect.addEventListener("change", () => {
  customDates.style.display =
    rangeSelect.value === "custom" ? "inline" : "none";
});

// Clean ugly UTF-8 subjects
function decodeSubject(subject) {
  if (!subject) return "";
  return subject
    .replace(/=\?UTF-8\?Q\?/gi, "")
    .replace(/\?=/g, "")
    .replace(/_/g, " ");
}

// Fetch & display emails
function loadEmails() {
  container.innerHTML = "";
  loader.style.display = "block";

  const range = rangeSelect.value;
  let url = `http://127.0.0.1:8000/emails?range=${range}`;

  if (range === "custom") {
    const from = document.getElementById("fromDate").value;
    const to = document.getElementById("toDate").value;

    if (!from || !to) {
      alert("Please select both dates");
      loader.style.display = "none";
      return;
    }

    url += `&from_date=${from}&to_date=${to}`;
  }

  fetch(url)
    .then(res => res.json())
    .then(data => {
      loader.style.display = "none";

      if (!data || data.length === 0) {
        container.innerHTML = "<p>No emails found.</p>";
        return;
      }

      data.forEach(mail => {
        const div = document.createElement("div");
        div.className = "email";

        div.innerHTML = `
          <div class="from">${mail.from || "Unknown sender"}</div>
          <div class="subject">${decodeSubject(mail.subject)}</div>
          <div class="date">${mail.date || ""}</div>
        `;

        container.appendChild(div);
      });
    })
    .catch(() => {
      loader.style.display = "none";
      container.innerHTML = "<p>Error loading emails.</p>";
    });
}

// Load emails on page load
loadEmails();
