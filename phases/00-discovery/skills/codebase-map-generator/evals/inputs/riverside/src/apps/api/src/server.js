const express = require("express");
const { auth } = require("./auth");
const requests = require("./routes/requests");
const contractors = require("./routes/contractors");

const app = express();
app.use(express.json());
app.use((req, res, next) => {
  res.set("Access-Control-Allow-Origin", process.env.WEB_ORIGIN);
  next();
});
app.get("/health", (req, res) => res.json({ ok: true }));
app.use("/api/requests", auth, requests);
app.use("/api/contractors", auth, contractors);

app.listen(process.env.PORT || 4000, () => console.log("api up"));
