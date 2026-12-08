const express = require("express");

module.exports = function (db) {
  const router = express.Router();

  router.get("/users", (req, res) => {
    db.all("SELECT * FROM users", (err, rows) => {
      res.json(rows);
    });
  });

  router.delete("/users/:id", (req, res) => {
    db.run("DELETE FROM users WHERE id = " + req.params.id, function (err) {
      if (err) return res.status(500).send(err.stack);
      res.json({ deleted: this.changes });
    });
  });

  return router;
};
