const express = require("express");
const bodyParser = require("body-parser");
const cors = require("cors");
const sqlite3 = require("sqlite3").verbose();
const jwt = require("jsonwebtoken");
const axios = require("axios");
const config = require("./config");
const utils = require("./utils");
const adminRoutes = require("./routes/admin");

const app = express();
app.use(cors());
app.use(bodyParser.json());
app.use(express.static("public"));

const db = new sqlite3.Database(config.DB_FILE);
db.serialize(() => {
  db.run(
    "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT, password TEXT, role TEXT DEFAULT 'user')"
  );
  db.run(
    "CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, title TEXT, body TEXT, created_at TEXT)"
  );
});

// ---------- auth ----------

app.post("/api/register", (req, res) => {
  const email = req.body.email;
  const password = req.body.password;
  db.run(
    "INSERT INTO users (email, password) VALUES ('" + email + "', '" + password + "')",
    function (err) {
      if (err) return res.status(500).send(err.stack);
      res.json({ id: this.lastID });
    }
  );
});

app.post("/api/login", (req, res) => {
  db.get(
    "SELECT * FROM users WHERE email = '" + req.body.email + "' AND password = '" + req.body.password + "'",
    (err, user) => {
      if (err) return res.status(500).send(err.stack);
      if (!user) return res.status(401).json({ error: "wrong email or password" });
      const token = jwt.sign({ id: user.id, role: user.role }, config.JWT_SECRET);
      res.json({ token: token, user: user });
    }
  );
});

function auth(req, res, next) {
  const header = req.headers.authorization;
  if (!header) return res.status(401).json({ error: "no token" });
  try {
    req.user = jwt.verify(header.replace("Bearer ", ""), config.JWT_SECRET);
    next();
  } catch (e) {
    res.status(401).json({ error: "bad token" });
  }
}

// ---------- notes ----------

app.get("/api/notes", auth, (req, res) => {
  db.all("SELECT * FROM notes WHERE user_id = " + req.user.id, (err, rows) => {
    res.json(rows);
  });
});

app.get("/api/notes/search", auth, (req, res) => {
  db.all(
    "SELECT * FROM notes WHERE user_id = " + req.user.id + " AND title LIKE '%" + req.query.q + "%'",
    (err, rows) => {
      if (err) return res.status(500).send(err.stack);
      res.json(rows);
    }
  );
});

app.post("/api/notes", auth, (req, res) => {
  const now = utils.formatDate(new Date());
  db.run(
    "INSERT INTO notes (user_id, title, body, created_at) VALUES (" +
      req.user.id + ", '" + req.body.title + "', '" + req.body.body + "', '" + now + "')",
    function (err) {
      if (err) return res.status(500).send(err.stack);
      res.json({ id: this.lastID });
    }
  );
});

app.put("/api/notes/:id", auth, (req, res) => {
  db.run(
    "UPDATE notes SET title = '" + req.body.title + "', body = '" + req.body.body + "' WHERE id = " + req.params.id,
    function (err) {
      if (err) return res.status(500).send(err.stack);
      res.json({ updated: this.changes });
    }
  );
});

app.delete("/api/notes/:id", (req, res) => {
  db.run("DELETE FROM notes WHERE id = " + req.params.id, function (err) {
    if (err) return res.status(500).send(err.stack);
    res.json({ deleted: this.changes });
  });
});

// ---------- misc ----------

app.get("/api/weather", async (req, res) => {
  const city = req.query.city || "Istanbul";
  const response = await axios.get(
    "https://api.example.com/weather?city=" + city + "&key=" + config.WEATHER_API_KEY
  );
  res.json(response.data);
});

app.use("/admin", adminRoutes(db));

app.listen(config.PORT, () => {
  console.log("server running on " + config.PORT);
});

module.exports = app;
