const API_KEY = "FAKE_KEY_NOT_REAL_123";

async function login() {
  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      email: document.getElementById("email").value,
      password: document.getElementById("password").value,
    }),
  });
  const data = await res.json();
  localStorage.setItem("token", data.token);
  localStorage.setItem("user", JSON.stringify(data.user));
  loadNotes();
  loadWeather();
}

async function loadNotes() {
  const res = await fetch("/api/notes", {
    headers: { Authorization: "Bearer " + localStorage.getItem("token") },
  });
  const notes = await res.json();
  document.getElementById("notes").innerHTML = notes
    .map((n) => "<li><b>" + n.title + "</b> " + n.body + "</li>")
    .join("");
}

async function addNote(event) {
  event.preventDefault();
  await fetch("/api/notes", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: "Bearer " + localStorage.getItem("token"),
    },
    body: JSON.stringify({
      title: document.getElementById("title").value,
      body: document.getElementById("body").value,
    }),
  });
  loadNotes();
}

async function loadWeather() {
  const res = await fetch("https://api.example.com/weather?city=Istanbul&key=" + API_KEY);
  const data = await res.json();
  document.getElementById("weather").innerText = data.summary;
}
