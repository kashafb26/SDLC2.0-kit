const jwt = require("jsonwebtoken");

// Tokens are issued by the lettings CRM (Reapit) SSO bridge; we only verify them.
function auth(req, res, next) {
  const token = (req.headers.authorization || "").replace("Bearer ", "");
  try {
    req.user = jwt.verify(token, process.env.JWT_SECRET, { algorithms: ["HS256"] });
    next();
  } catch {
    res.status(401).json({ error: "unauthorised" });
  }
}

function requireRole(...roles) {
  return (req, res, next) => (roles.includes(req.user.role) ? next() : res.status(403).end());
}

module.exports = { auth, requireRole };
