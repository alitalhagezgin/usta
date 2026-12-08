const sqlite3 = require("sqlite3").verbose();
const config = require("./config");

const db = new sqlite3.Database(config.DB_FILE);

db.serialize(() => {
  db.run("INSERT INTO users (email, password, role) VALUES ('" + config.ADMIN_EMAIL + "', 'admin123', 'admin')");
  db.run("INSERT INTO notes (user_id, title, body, created_at) VALUES (1, 'Welcome', 'First note', '2024-1-1')");
});

db.close();
