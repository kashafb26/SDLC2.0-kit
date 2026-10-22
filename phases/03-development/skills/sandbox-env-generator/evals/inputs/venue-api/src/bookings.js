const log = require('./logger'); // level from LOG_LEVEL

app.use((req, res, next) => { log.debug('request', { path: req.path, body: req.body }); next(); });

app.get('/venues/:venueId/bookings', async (req, res) => {
  const bookings = await db.query('SELECT * FROM booking WHERE venue_id = $1', [req.params.venueId]); // no LIMIT
  for (const b of bookings.rows) {
    b.space = (await db.query('SELECT * FROM space WHERE id = $1', [b.space_id])).rows[0];
    b.organiser = (await db.query('SELECT * FROM organiser WHERE id = $1', [b.organiser_id])).rows[0];
  }
  res.json(bookings.rows);
});
