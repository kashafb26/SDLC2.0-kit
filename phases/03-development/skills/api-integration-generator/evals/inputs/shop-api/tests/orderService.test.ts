import { describe, it, expect } from 'vitest'
import { getOrder } from '../src/orders/orderService.js'
describe('orderService', () => {
  it('throws NotFoundError for unknown orders', () => { expect(() => getOrder('nope')).toThrow('not found') })
})
