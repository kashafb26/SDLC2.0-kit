const express = require("express");
const db = require("../db");
const { requireRole } = require("../auth");

const router = express.Router();
router.get("/", requireRole("lettings"), async (req, res) => {
  const { trade } = req.query;
  const { rows } = trade
    ? await db.query("SELECT * FROM contractors WHERE trade = $1", [trade])
    : await db.query("SELECT * FROM contractors");
  res.json(rows);
});
module.exports = router;
