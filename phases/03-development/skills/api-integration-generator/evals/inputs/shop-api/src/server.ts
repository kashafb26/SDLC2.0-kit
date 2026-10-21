import express from 'express'
import { config } from './config.js'
import { logger } from './logger.js'
export const app = express()
app.use(express.json())
app.get('/health', (_req, res) => { res.json({ ok: true }) })
// Routes are registered here; webhook routes need the raw body.
if (process.env.NODE_ENV !== 'test') app.listen(config.port, () => logger.info('listening', { port: config.port }))
