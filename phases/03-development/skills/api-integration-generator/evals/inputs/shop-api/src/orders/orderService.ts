import { NotFoundError } from '../errors.js'
export interface Order { id: string; customerName: string; address: { line1: string; city: string; postcode: string; country: string }; status: 'paid' | 'shipped' | 'delivered' }
const orders = new Map<string, Order>()
export function getOrder(id: string): Order {
  const order = orders.get(id)
  if (!order) throw new NotFoundError('ORDER_NOT_FOUND', `Order ${id} not found`)
  return order
}
export function markShipped(id: string): void { getOrder(id).status = 'shipped' }
export function markDelivered(id: string): void { getOrder(id).status = 'delivered' }
